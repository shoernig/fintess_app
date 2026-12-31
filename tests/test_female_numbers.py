import unittest
from datetime import date
from types import SimpleNamespace
from unittest.mock import patch

from src.female_numbers import delete_period_entry, update_period_entry


class DeletePeriodEntryTests(unittest.TestCase):
    def test_deletes_the_selected_period_id(self):
        session_state = {
            "period_delete_action": SimpleNamespace(row=1),
            "period_to_edit": 34,
        }
        with (
            patch("src.female_numbers.st.session_state", session_state),
            patch("src.female_numbers.execute_query") as execute_query,
        ):
            delete_period_entry((12, 34))

        self.assertNotIn("period_to_edit", session_state)
        execute_query.assert_called_once_with(
            "DELETE FROM periods WHERE id = :id",
            {"id": 34},
        )

    def test_updates_the_selected_period_dates(self):
        with patch("src.female_numbers.execute_query") as execute_query:
            updated = update_period_entry(
                34,
                date(2026, 1, 2),
                date(2026, 1, 6),
            )

        self.assertTrue(updated)
        execute_query.assert_called_once_with(
            """
        UPDATE periods
        SET start_date = :start_date, end_date = :end_date
        WHERE id = :id
        """,
            {
                "id": 34,
                "start_date": date(2026, 1, 2),
                "end_date": date(2026, 1, 6),
            },
        )

    def test_rejects_end_date_before_start_date(self):
        with patch("src.female_numbers.execute_query") as execute_query:
            updated = update_period_entry(
                34,
                date(2026, 1, 6),
                date(2026, 1, 2),
            )

        self.assertFalse(updated)
        execute_query.assert_not_called()


if __name__ == "__main__":
    unittest.main()
