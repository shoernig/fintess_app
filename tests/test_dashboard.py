import unittest
from datetime import date, timedelta

import pandas as pd

from src.dashboard import build_mood_heatmap_data, cycle_phase_for_day


class CyclePhaseTests(unittest.TestCase):
    def test_cycle_day_maps_to_expected_phase(self):
        self.assertEqual(cycle_phase_for_day(1, 28, 5), "Menstruation")
        self.assertEqual(cycle_phase_for_day(6, 28, 5), "Follikelphase")
        self.assertEqual(cycle_phase_for_day(10, 28, 5), "Fruchtbare Tage")
        self.assertEqual(cycle_phase_for_day(15, 28, 5), "Eisprung")
        self.assertEqual(cycle_phase_for_day(17, 28, 5), "Lutealphase")

    def test_heatmap_averages_moods_by_phase_and_activity(self):
        cycle_start = date(2026, 1, 1)
        entries = pd.DataFrame(
            [
                {
                    "date": cycle_start,
                    "activity": "Padel",
                    "mood_after": "worse",
                },
                {
                    "date": cycle_start + timedelta(days=2),
                    "activity": "Padel",
                    "mood_after": "better",
                },
                {
                    "date": cycle_start + timedelta(days=1),
                    "activity": "Laufen",
                    "mood_after": "worse",
                },
                {
                    "date": cycle_start + timedelta(days=2),
                    "activity": "Radfahren",
                    "mood_after": "neutral",
                },
                {
                    "date": cycle_start + timedelta(days=3),
                    "activity": "Schwimmen",
                    "mood_after": "better",
                },
                {
                    "date": cycle_start + timedelta(days=5),
                    "activity": "Yoga",
                    "mood_after": "neutral",
                },
                {
                    "date": cycle_start - timedelta(days=1),
                    "activity": "Yoga",
                    "mood_after": "better",
                },
            ]
        )

        heatmap_data = build_mood_heatmap_data(
            entries,
            [cycle_start],
            cycle_length=28,
            period_duration=5,
        )

        self.assertEqual(
            heatmap_data.loc["Menstruation", "Padel"],
            0,
        )
        self.assertEqual(
            heatmap_data.loc["Follikelphase", "Yoga"],
            0,
        )
        self.assertEqual(heatmap_data.loc["Menstruation", "Laufen"], -1)
        self.assertEqual(heatmap_data.loc["Menstruation", "Radfahren"], 0)
        self.assertEqual(heatmap_data.loc["Menstruation", "Schwimmen"], 1)
        self.assertNotIn("Lutealphase", heatmap_data.index)
