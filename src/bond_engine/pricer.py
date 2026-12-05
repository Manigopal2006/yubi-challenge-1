from dataclasses import asdict
from datetime import date
from decimal import Decimal, getcontext
from math import exp

from .schedule import adjust, schedule
from .day_count import year_fraction
from .models import PricingRequest
from .elasticity import estimate_demand

getcontext().prec = 34
D = Decimal


def _curve_rate(t: Decimal, nodes) -> Decimal:
    if not nodes:
        raise ValueError("curve must contain at least one node")
    ordered = sorted(nodes, key=lambda n: n.tenor_years)
    if any(n.tenor_years <= 0 for n in ordered) or any(a.tenor_years == b.tenor_years for a, b in zip(ordered, ordered[1:])):
        raise ValueError("curve tenors must be positive and unique")
    if t <= ordered[0].tenor_years:
        return ordered[0].zero_rate
    for left, right in zip(ordered, ordered[1:]):
        if t <= right.tenor_years:
            w = (t-left.tenor_years)/(right.tenor_years-left.tenor_years)
            return left.zero_rate + w*(right.zero_rate-left.zero_rate)
    return ordered[-1].zero_rate


def price_bond(request: PricingRequest) -> dict:
    b, settle = request.bond, request.settlement_date
    if b.face <= 0 or b.coupon_rate < 0 or b.frequency not in (1, 2, 4, 12):
        raise ValueError("face must be positive, coupon non-negative, and frequency supported")
    if settle < b.issue_date or settle >= b.maturity_date:
        raise ValueError("settlement must be on/after issue and before maturity")
    dates = schedule(b.issue_date, b.maturity_date, b.frequency, b.end_of_month, b.stub)
    payments = [adjust(d, b.business_day, b.calendar) for d in dates[1:]]
    coupon = b.face*b.coupon_rate/D(b.frequency)
    previous_candidates = [d for d in dates[:-1] if d <= settle]
    previous = previous_candidates[-1] if previous_candidates else dates[0]
    next_unadjusted = next(d for d in dates[1:] if d > settle)
    period_fraction = year_fraction(previous, next_unadjusted, b.day_count, b.frequency)
    accrued_fraction = year_fraction(previous, settle, b.day_count, b.frequency)
    accrued = coupon * accrued_fraction / period_fraction if b.day_count == "ACT/ACT-ICMA" else b.face*b.coupon_rate*accrued_fraction
    flows = []
    for i, (unadjusted, payment_date) in enumerate(zip(dates[1:], payments)):
        if payment_date <= settle:
            continue
        amount = coupon
        if unadjusted == b.maturity_date:
            amount += b.face
        t = year_fraction(settle, payment_date, "ACT/365F")
        rate = _curve_rate(t, request.curve)
        # Continuous compounding, with deterministic Decimal exponentiation.
        discount = D(str(exp(-float(rate*t))))
        pv = amount*discount
        flows.append({"date": payment_date.isoformat(), "amount": amount, "discount_factor": discount, "present_value": pv})
    dirty = sum((f["present_value"] for f in flows), D(0))
    clean = dirty-accrued
    modified_duration = D(0) if dirty == 0 else sum((f["present_value"]*year_fraction(settle, date.fromisoformat(f["date"]), "ACT/365F") for f in flows), D(0))/dirty
    convexity = D(0) if dirty == 0 else sum((f["present_value"]*year_fraction(settle, date.fromisoformat(f["date"]), "ACT/365F")**2 for f in flows), D(0))/dirty
    demand = estimate_demand(clean, request.reference_price, request.reference_demand, request.elasticity)
    return {
        "bond_id": b.identifier, "settlement_date": settle.isoformat(), "currency_units": "per face amount",
        "clean_price": clean, "dirty_price": dirty, "accrued_interest": accrued,
        "modified_duration_years": modified_duration, "convexity_years_squared": convexity,
        "estimated_demand": demand, "cash_flows": flows,
    }
