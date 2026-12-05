import json
import sys
from datetime import date
from decimal import Decimal

from .pricer import price_bond
from .models import Bond, CurveNode, PricingRequest


def load_request(data):
    bd = data["bond"]
    bond = Bond(
        identifier=bd["identifier"], issue_date=date.fromisoformat(bd["issue_date"]),
        maturity_date=date.fromisoformat(bd["maturity_date"]), coupon_rate=Decimal(str(bd["coupon_rate"])),
        frequency=int(bd.get("frequency", 2)), face=Decimal(str(bd.get("face", 100))),
        day_count=bd.get("day_count", "ACT/ACT-ICMA"), business_day=bd.get("business_day", "NONE"),
        calendar=bd.get("calendar", "WEEKEND"), end_of_month=bool(bd.get("end_of_month", False)),
        stub=bd.get("stub", "SHORT_FRONT"),
    )
    nodes = tuple(CurveNode(Decimal(str(n["tenor_years"])), Decimal(str(n["zero_rate"]))) for n in data["curve"])
    return PricingRequest(bond, date.fromisoformat(data["settlement_date"]), nodes,
        Decimal(str(data.get("elasticity", 1))), Decimal(str(data.get("reference_price", 100))),
        Decimal(str(data.get("reference_demand", 1))))


def _serialize(value):
    if isinstance(value, Decimal):
        return format(value, ".12f")
    raise TypeError(type(value).__name__)


def main():
    try:
        raw = json.load(sys.stdin)
        result = price_bond(load_request(raw))
        json.dump(result, sys.stdout, default=_serialize, indent=2)
        sys.stdout.write("\n")
    except (ValueError, KeyError, TypeError, StopIteration) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
