import unittest
from datetime import date
from decimal import Decimal as D

from bond_engine.day_count import year_fraction


class DayCountTests(unittest.TestCase):
    def test_act_360(self):
        self.assertEqual(year_fraction(date(2024, 1, 1), date(2024, 7, 1), "ACT/360"), D(182)/360)

    def test_act_act_splits_leap_year(self):
        value = year_fraction(date(2023, 7, 1), date(2024, 7, 1), "ACT/ACT")
        self.assertEqual(value, D(184)/365 + D(182)/366)
