import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src.female_numbers import delete_period_entry


class DeletePeriodEntryTests(unittest.TestCase):
    def test_deletes_the_selected_period_id(self):
        session_state = {
            "period_delete_action": SimpleNamespace(row=1),
        }
        with (
            patch("src.female_numbers.st.session_state", session_state),
            patch("src.female_numbers.execute_query") as execute_query,
        ):
            delete_period_entry((12, 34))

        execute_query.assert_called_once_with(
            "DELETE FROM periods WHERE id = :id",
            {"id": 34},
        )


if __name__ == "__main__":
    unittest.main()
