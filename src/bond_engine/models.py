from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Bond:
    identifier: str
    issue_date: date
    maturity_date: date
    coupon_rate: Decimal
    frequency: int = 2
    face: Decimal = Decimal("100")
    day_count: str = "ACT/ACT-ICMA"
    business_day: str = "NONE"
    calendar: str = "WEEKEND"
    end_of_month: bool = False
    stub: str = "SHORT_FRONT"


@dataclass(frozen=True)
class CurveNode:
    tenor_years: Decimal
    zero_rate: Decimal


@dataclass(frozen=True)
class PricingRequest:
    bond: Bond
    settlement_date: date
    curve: tuple[CurveNode, ...]
    elasticity: Decimal = Decimal("1")
    reference_price: Decimal = Decimal("100")
    reference_demand: Decimal = Decimal("1")
