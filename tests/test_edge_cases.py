import unittest
from datetime import date

from bond_engine.schedule import adjust, schedule


class EdgeCaseTests(unittest.TestCase):
    def test_leap_month_end_schedule(self):
        self.assertEqual(schedule(date(2024, 2, 29), date(2025, 2, 28), 2, True, "SHORT_FRONT"),
                         [date(2024, 2, 29), date(2024, 8, 31), date(2025, 2, 28)])

    def test_modified_following_stays_in_month(self):
        self.assertEqual(adjust(date(2022, 7, 31), "MODIFIED_FOLLOWING"), date(2022, 7, 29))
