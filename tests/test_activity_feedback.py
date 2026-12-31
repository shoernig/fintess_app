import unittest
from unittest.mock import patch

from src.activity_feedback import (
    FEEDBACK_LABEL_TO_VALUE,
    MOOD_LABEL_TO_VALUE,
    feedback_icon_svg,
    feedback_label,
    mood_label,
    mood_marker,
    update_feedback,
)


class ActivityFeedbackTests(unittest.TestCase):
    def test_feedback_options_include_good_bad_and_no_answer(self):
        self.assertEqual(
            FEEDBACK_LABEL_TO_VALUE,
            {
                "Keine Angabe": "none",
                "Gut gelaufen": "good",
                "Nicht gut gelaufen": "bad",
            },
        )

    def test_mood_options_and_markers_include_three_states_and_no_answer(self):
        self.assertEqual(
            MOOD_LABEL_TO_VALUE,
            {
                "Keine Angabe": "none",
                "Schlechter": "worse",
                "Neutral": "neutral",
                "Besser": "better",
            },
        )
        self.assertEqual(
            {
                "worse": mood_marker("worse"),
                "neutral": mood_marker("neutral"),
                "better": mood_marker("better"),
            },
            {"worse": "🙁", "neutral": "😐", "better": "😊"},
        )
        self.assertEqual(mood_marker("none"), "")
        self.assertEqual(mood_label("none"), "Keine Angabe")

    def test_feedback_icons_use_distinct_filled_colors(self):
        good_icon = feedback_icon_svg("good")
        bad_icon = feedback_icon_svg("bad")

        self.assertIn('fill="#15803D"', good_icon)
        self.assertIn('fill="#B91C1C"', bad_icon)
        self.assertEqual(feedback_icon_svg("none"), "")
        self.assertEqual(feedback_label("none"), "Keine Angabe")

    def test_updates_feedback_for_an_existing_entry(self):
        with patch("src.activity_feedback.execute_query") as execute_query:
            update_feedback("activities", 17, "bad", "better")

        execute_query.assert_called_once_with(
            "UPDATE activities "
            "SET feedback = :feedback, mood_after = :mood_after WHERE id = :id",
            {"id": 17, "feedback": "bad", "mood_after": "better"},
        )

    def test_rejects_invalid_table_or_feedback(self):
        with patch("src.activity_feedback.execute_query") as execute_query:
            with self.assertRaises(ValueError):
                update_feedback("nutrition", 17, "good", "neutral")
            with self.assertRaises(ValueError):
                update_feedback("activities", 17, "invalid", "neutral")
            with self.assertRaises(ValueError):
                update_feedback("activities", 17, "good", "invalid")

        execute_query.assert_not_called()


if __name__ == "__main__":
    unittest.main()
