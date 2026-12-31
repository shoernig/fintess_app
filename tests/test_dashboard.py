import unittest
from datetime import date, timedelta
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

from src.dashboard import (
    CYCLE_RING_CHART_HEIGHT,
    CYCLE_RING_CHART_WIDTH,
    build_mood_heatmap_data,
    cycle_phase_day_counts,
    cycle_phase_for_day,
)


class CyclePhaseTests(unittest.TestCase):
    def test_cycle_day_maps_to_expected_phase(self):
        self.assertEqual(cycle_phase_for_day(1, 28, 5), "Menstruation")
        self.assertEqual(cycle_phase_for_day(6, 28, 5), "Follikelphase")
        self.assertEqual(cycle_phase_for_day(10, 28, 5), "Fruchtbare Tage")
        self.assertEqual(cycle_phase_for_day(15, 28, 5), "Eisprung")
        self.assertEqual(cycle_phase_for_day(17, 28, 5), "Lutealphase")

    def test_phase_day_counts_partition_the_cycle(self):
        self.assertEqual(
            cycle_phase_day_counts(28, 5),
            {
                "Menstruation": 5,
                "Follikelphase": 4,
                "Fruchtbare Tage": 6,
                "Eisprung": 1,
                "Lutealphase": 12,
            },
        )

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

    def test_dashboard_renders_cycle_ring_and_hides_heatmap_numbers(self):
        cycle_start = date.today() - timedelta(days=20)
        mood_entries = pd.DataFrame(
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
            ]
        )
        month_sports = pd.DataFrame(
            [
                {
                    "date": cycle_start,
                    "sport": "Padel",
                    "feedback": "good",
                    "mood_after": "better",
                },
                {
                    "date": cycle_start + timedelta(days=1),
                    "sport": "<script>alert(1)</script>",
                    "feedback": "good",
                    "mood_after": "better",
                },
            ]
        )
        month_hobbies = pd.DataFrame(
            [
                {
                    "date": cycle_start,
                    "hobby": "Geige",
                    "feedback": "bad",
                    "mood_after": "neutral",
                },
                {
                    "date": cycle_start,
                    "hobby": "Malen",
                    "feedback": "good",
                    "mood_after": "worse",
                },
            ]
        )

        def fetch_data(query, params=None):
            if "FROM nutrition" in query:
                return pd.DataFrame(columns=["calories", "protein"])
            if "FROM periods" in query and "WHERE start_date <=" in query:
                return pd.DataFrame(columns=["start_date", "end_date"])
            if "FROM periods" in query:
                return pd.DataFrame(
                    [
                        {
                            "start_date": cycle_start,
                            "end_date": cycle_start + timedelta(days=4),
                        }
                    ]
                )
            if "FROM cycle_settings" in query:
                return pd.DataFrame(columns=["key", "value"])
            if "EXTRACT(YEAR" in query:
                return pd.DataFrame([{"year": date.today().year}])
            if "FROM activities" in query and "UNION ALL" in query:
                return mood_entries
            if "FROM activities" in query:
                return month_sports
            if "FROM hobbies" in query:
                return month_hobbies
            self.fail(f"Unexpected query: {query}")

        with patch("src.dashboard.fetch_data", side_effect=fetch_data):
            app = AppTest.from_string(
                "from src.dashboard import dashboard_page\ndashboard_page()"
            ).run()

        self.assertFalse(app.exception)
        day_popovers = app.get("popover")
        self.assertEqual(
            [popover.proto.popover.label for popover in day_popovers],
            ["+1"],
        )
        self.assertEqual(
            [popover.proto.popover.icon for popover in day_popovers],
            [":material/more_horiz:"],
        )
        calendar_cells = [
            element
            for element in app.get("container")
            if element.key is not None
            and element.key.startswith("calendar_day_")
        ]
        self.assertTrue(calendar_cells)
        self.assertTrue(
            all(
                cell.proto.height_config.pixel_height == 136
                for cell in calendar_cells
            )
        )
        calendar_text = [element.value for element in app.markdown]
        self.assertTrue(
            any(
                "fitness_center" in value and "Padel" in value
                for value in calendar_text
            )
        )
        self.assertTrue(
            any(
                "interests" in value and "Geige" in value
                for value in calendar_text
            )
        )
        self.assertTrue(any("Malen" in value for value in calendar_text))
        self.assertTrue(
            any('fill="#15803D"' in value for value in calendar_text)
        )
        self.assertTrue(
            any('fill="#B91C1C"' in value for value in calendar_text)
        )
        self.assertTrue(
            any("&lt;script&gt;alert(1)&lt;/script&gt;" in value for value in calendar_text)
        )
        self.assertFalse(any("<script>" in value for value in calendar_text))
        chart_specs = {
            chart.spec["series"][0]["type"]: chart.spec
            for chart in app.echarts_chart
        }
        self.assertEqual(set(chart_specs), {"pie", "heatmap"})
        cycle_ring = chart_specs["pie"]
        gauge = cycle_ring["series"][1]
        plot_right = (
            float(gauge["center"][0].rstrip("%")) / 100
            * CYCLE_RING_CHART_WIDTH
            + float(gauge["radius"].rstrip("%")) / 100
            * min(CYCLE_RING_CHART_WIDTH, CYCLE_RING_CHART_HEIGHT)
            / 2
        )
        legend_left = (
            float(cycle_ring["legend"]["left"].rstrip("%")) / 100
            * CYCLE_RING_CHART_WIDTH
        )
        self.assertGreater(legend_left - plot_right, 12)
        self.assertEqual(
            [series["type"] for series in cycle_ring["series"]],
            ["pie", "gauge"],
        )
        self.assertEqual(
            [
                (phase["name"], phase["value"])
                for phase in cycle_ring["series"][0]["data"]
            ],
            [
                ("Menstruation", 5),
                ("Follikelphase", 4),
                ("Fruchtbare Tage", 6),
                ("Eisprung", 1),
                ("Lutealphase", 12),
            ],
        )
        self.assertEqual(
            cycle_ring["series"][1]["data"][0]["value"],
            21,
        )
        self.assertEqual(
            cycle_ring["series"][1]["max"],
            28,
        )
        self.assertEqual(cycle_ring["title"]["text"], "Tag 21")
        self.assertEqual(
            chart_specs["heatmap"]["series"][0]["label"]["show"],
            False,
        )
        for axis_name in ("xAxis", "yAxis"):
            axis_label = chart_specs["heatmap"][axis_name]["axisLabel"]
            self.assertEqual(axis_label["fontSize"], 13)
            self.assertEqual(axis_label["fontWeight"], "bold")
