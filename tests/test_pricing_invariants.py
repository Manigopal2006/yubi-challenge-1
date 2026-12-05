import unittest
from datetime import date
from decimal import Decimal as D

from bond_engine.pricer import price_bond
from bond_engine.models import Bond, CurveNode, PricingRequest


class PricingInvariantTests(unittest.TestCase):
    def request(self, rate):
        bond = Bond("T", date(2024, 1, 15), date(2026, 1, 15), D("0.05"), 2)
        return PricingRequest(bond, date(2025, 1, 15), (CurveNode(D("0.5"), D(rate)), CurveNode(D("2"), D(rate))))

    def test_clean_plus_accrued_equals_dirty(self):
        result = price_bond(self.request("0.04"))
        self.assertAlmostEqual(float(result["clean_price"] + result["accrued_interest"]), float(result["dirty_price"]), places=12)

    def test_positive_rate_price_below_zero_rate_price(self):
        low = price_bond(self.request("0.01"))["dirty_price"]
        high = price_bond(self.request("0.08"))["dirty_price"]
        self.assertGreater(low, high)

    def test_all_future_flows_have_positive_dates(self):
        result = price_bond(self.request("0.04"))
        self.assertTrue(all(date.fromisoformat(flow["date"]) > date(2025, 1, 15) for flow in result["cash_flows"]))
        self.assertEqual(result["cash_flows"][-1]["amount"], D("102.50"))

    def test_invalid_settlement_rejected(self):
        req = self.request("0.04")
        invalid = PricingRequest(req.bond, req.bond.maturity_date, req.curve)
        with self.assertRaises(ValueError):
            price_bond(invalid)


if __name__ == "__main__":
    unittest.main()
