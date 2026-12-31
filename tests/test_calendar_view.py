import unittest
from datetime import date, timedelta

from src.calendar_view import calendar_day_key, month_calendar_days


class MonthCalendarDaysTests(unittest.TestCase):
    def test_month_grid_includes_adjacent_dates_for_complete_weeks(self):
        days = month_calendar_days(2026, 12)

        self.assertEqual(days[0], date(2026, 11, 30))
        self.assertEqual(days[-1], date(2027, 1, 3))
        self.assertEqual(len(days) % 7, 0)
        self.assertTrue(
            all(
                following == current + timedelta(days=1)
                for current, following in zip(days, days[1:])
            )
        )

    def test_calendar_day_key_is_stable_by_prefix_and_date(self):
        self.assertEqual(
            calendar_day_key("period_calendar_day", date(2026, 12, 1)),
            "period_calendar_day_2026-12-01",
        )


if __name__ == "__main__":
    unittest.main()
