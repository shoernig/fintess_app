import calendar
import colorsys
import hashlib
from datetime import date, timedelta
from html import escape

import pandas as pd
import streamlit as st

from src.activity_feedback import (
    feedback_icon_svg,
    feedback_label,
    mood_marker,
    render_feedback_legend,
)
from src.calendar_view import (
    month_calendar_days,
    render_calendar_controls,
    render_month_calendar,
)
from src.database import fetch_data


ACTIVITY_COLORS = {
    "Padel": "#1565C0",
    "Bouldern": "#E65100",
    "Badminton": "#7B1FA2",
    "Fitnessstudio": "#2E7D32",
    "Geige": "#D32F2F",
    "Gitarre": "#FBC02D",
    "Klavier": "#0288D1",
    "Malen": "#C2185B",
}

MOOD_SCORE_BY_VALUE = {"worse": -1, "neutral": 0, "better": 1}
CYCLE_PHASE_ORDER = [
    "Menstruation",
    "Follikelphase",
    "Fruchtbare Tage",
    "Eisprung",
    "Lutealphase",
]
CYCLE_PHASE_COLORS = {
    "Menstruation": "#D9B6B0",
    "Follikelphase": "#B7CCBB",
    "Fruchtbare Tage": "#E7D7A8",
    "Eisprung": "#AFC9D5",
    "Lutealphase": "#C7C3D9",
}
CYCLE_RING_CHART_WIDTH = 280
CYCLE_RING_CHART_HEIGHT = 180
MAX_VISIBLE_CALENDAR_ACTIVITIES = 2


def activity_color(sport):
    if sport in ACTIVITY_COLORS:
        return ACTIVITY_COLORS[sport]

    digest = hashlib.sha256(sport.casefold().encode("utf-8")).digest()
    hue = int.from_bytes(digest[:2], "big") / 65535
    red, green, blue = colorsys.hsv_to_rgb(hue, 0.68, 0.7)
    return f"#{round(red * 255):02X}{round(green * 255):02X}{round(blue * 255):02X}"


def activity_background_color(sport):
    color = activity_color(sport)
    channels = (int(color[index:index + 2], 16) for index in (1, 3, 5))
    return "#" + "".join(
        f"{round(channel * 0.16 + 255 * 0.84):02X}"
        for channel in channels
    )


def activity_icon(activity_type):
    return "fitness_center" if activity_type == "sport" else "interests"


def cycle_phase_for_day(cycle_day, cycle_length, period_duration):
    if cycle_day <= period_duration:
        return "Menstruation"

    ovulation_day = cycle_length - 13
    fertile_start = ovulation_day - 5
    fertile_end = ovulation_day + 1

    if cycle_day == ovulation_day:
        return "Eisprung"
    if fertile_start <= cycle_day <= fertile_end:
        return "Fruchtbare Tage"
    if cycle_day < fertile_start:
        return "Follikelphase"
    return "Lutealphase"


def cycle_phase_day_counts(cycle_length, period_duration):
    return {
        phase: sum(
            cycle_phase_for_day(day, cycle_length, period_duration) == phase
            for day in range(1, cycle_length + 1)
        )
        for phase in CYCLE_PHASE_ORDER
    }


def build_mood_heatmap_data(
    mood_entries,
    cycle_starts,
    cycle_length,
    period_duration,
):
    entries = []
    for _, entry in mood_entries.iterrows():
        entry_date = date.fromisoformat(str(entry["date"])[:10])
        cycle_start = next(
            (start for start in cycle_starts if start <= entry_date),
            None,
        )
        if cycle_start is None:
            continue

        cycle_day = ((entry_date - cycle_start).days % cycle_length) + 1
        entries.append(
            {
                "Zyklusphase": cycle_phase_for_day(
                    cycle_day,
                    cycle_length,
                    period_duration,
                ),
                "Aktivität": str(entry["activity"]),
                "Mood": MOOD_SCORE_BY_VALUE[str(entry["mood_after"])],
            }
        )

    if not entries:
        return pd.DataFrame()

    heatmap_data = pd.DataFrame(entries).pivot_table(
        index="Zyklusphase",
        columns="Aktivität",
        values="Mood",
        aggfunc="mean",
    )
    phase_order = [
        phase for phase in CYCLE_PHASE_ORDER if phase in heatmap_data.index
    ]
    return heatmap_data.reindex(phase_order)


def dashboard_page():

    st.title("Fitness Dashboard", icon=":material/dashboard:")
    st.caption("Dein Überblick über Ernährung, Bewegung und Zyklus.")

    today = date.today()

    nutrition = fetch_data(
        "SELECT * FROM nutrition WHERE date = :date",
        {"date": today}
    )

    protein = nutrition["protein"].sum() if not nutrition.empty else 0

    cycle_phase = "Nicht verfügbar"
    cycle_help = "Noch keine Periode eingetragen."
    cycle_day = None

    periods = fetch_data("""
        SELECT start_date, end_date
        FROM periods
        ORDER BY start_date DESC
    """)

    settings = fetch_data(
        "SELECT key, value FROM cycle_settings"
    )
    saved_settings = (
        dict(zip(settings["key"], settings["value"]))
        if not settings.empty
        else {}
    )
    cycle_length = int(saved_settings.get("cycle_length", 28))
    period_duration = int(saved_settings.get("period_duration", 5))

    if not periods.empty:
        last_period_start = date.fromisoformat(
            str(periods.iloc[0]["start_date"])[:10]
        )

        if today >= last_period_start:
            cycle_day = (
                (today - last_period_start).days % cycle_length
            ) + 1

            cycle_phase = cycle_phase_for_day(
                cycle_day,
                cycle_length,
                period_duration,
            )

            cycle_help = f"Zyklustag {cycle_day} von {cycle_length}"

    st.subheader("Heute")

    protein_col, cycle_col = st.columns(
        [1, 1.25],
        gap="medium",
        vertical_alignment="center",
        border=True,
    )
    protein_col.metric(
        "Protein",
        f"{protein:.1f} g",
    )
    with cycle_col.container(
        horizontal=True,
        gap="small",
        vertical_alignment="center",
    ):
        if cycle_day is not None:
            phase_days = cycle_phase_day_counts(
                cycle_length,
                period_duration,
            )
            phase_data = [
                {
                    "name": phase,
                    "value": phase_days[phase],
                    "itemStyle": {
                        "color": CYCLE_PHASE_COLORS[phase],
                    },
                }
                for phase in CYCLE_PHASE_ORDER
                if phase_days[phase] > 0
            ]
            st.echarts_chart(
                {
                    "tooltip": {
                        "trigger": "item",
                        "valueFormatter": "%d Tage",
                    },
                    "legend": {
                        "orient": "vertical",
                        "left": "58%",
                        "top": "middle",
                        "itemWidth": 9,
                        "itemHeight": 9,
                        "itemGap": 8,
                        "textStyle": {"fontSize": 11},
                    },
                    "title": {
                        "text": f"Tag {cycle_day}",
                        "subtext": f"von {cycle_length}",
                        "left": "24%",
                        "top": "middle",
                        "textAlign": "center",
                        "itemGap": 2,
                        "textStyle": {"fontSize": 14},
                        "subtextStyle": {"fontSize": 11},
                    },
                    "series": [
                        {
                            "type": "pie",
                            "name": "Zyklusphasen",
                            "center": ["24%", "50%"],
                            "radius": ["48%", "70%"],
                            "startAngle": 90,
                            "clockwise": True,
                            "padAngle": 2,
                            "label": {"show": False},
                            "emphasis": {
                                "scale": True,
                                "scaleSize": 3,
                            },
                            "data": phase_data,
                        },
                        {
                            "type": "gauge",
                            "min": 0,
                            "max": cycle_length,
                            "center": ["24%", "50%"],
                            "radius": "74%",
                            "startAngle": 90,
                            "endAngle": -270,
                            "axisLine": {
                                "lineStyle": {
                                    "width": 3,
                                    "color": [
                                        [1, "rgba(102, 139, 112, 0.18)"]
                                    ],
                                },
                            },
                            "progress": {
                                "show": True,
                                "roundCap": True,
                                "width": 3,
                                "itemStyle": {"color": "#668B70"},
                            },
                            "pointer": {"show": False},
                            "axisTick": {"show": False},
                            "splitLine": {"show": False},
                            "axisLabel": {"show": False},
                            "anchor": {"show": False},
                            "title": {"show": False},
                            "detail": {"show": False},
                            "data": [{"value": cycle_day}],
                        },
                    ],
                },
                width=CYCLE_RING_CHART_WIDTH,
                height=CYCLE_RING_CHART_HEIGHT,
                alt=(
                    f"Zyklustag {cycle_day} von {cycle_length}; "
                    f"aktuelle Phase: {cycle_phase}."
                ),
            )
        st.metric(
            "Aktuelle Zyklusphase",
            cycle_phase,
            help=cycle_help,
        )

    st.divider()

    st.subheader(
        "Aktivitäten im Kalender",
        icon=":material/calendar_month:",
    )
    render_feedback_legend()
    st.caption(
        ":material/fitness_center: Sport · :material/interests: Hobby · "
        "Farbe kennzeichnet die Aktivität; +N zeigt weitere Einträge."
    )

    year_data = fetch_data(
        "SELECT DISTINCT EXTRACT(YEAR FROM date)::INTEGER AS year "
        "FROM activities"
    )
    years = {today.year, today.year + 1}
    years.update(int(year) for year in year_data["year"].dropna())
    year_options = sorted(years)

    selected_year, selected_month = render_calendar_controls(
        year_options,
        today.year,
        today.month,
        "dashboard_activity",
    )

    start_date = date(selected_year, selected_month, 1)
    end_date = date(
        selected_year,
        selected_month,
        calendar.monthrange(selected_year, selected_month)[1]
    )
    visible_days = month_calendar_days(selected_year, selected_month)
    calendar_start = visible_days[0]
    calendar_end = visible_days[-1]
    period_days = set()
    logged_periods = fetch_data(
        """
        SELECT start_date, COALESCE(end_date, start_date) AS end_date
        FROM periods
        WHERE start_date <= :end_date
          AND COALESCE(end_date, start_date) >= :start_date
        ORDER BY start_date
        """,
        {"end_date": calendar_end, "start_date": calendar_start}
    )
    for _, period in logged_periods.iterrows():
        period_start = max(
            date.fromisoformat(str(period["start_date"])[:10]),
            calendar_start
        )
        period_end = min(
            date.fromisoformat(str(period["end_date"])[:10]),
            calendar_end
        )
        period_days.update(
            period_start + timedelta(days=offset)
            for offset in range((period_end - period_start).days + 1)
        )

    month_sports = fetch_data(
        """
        SELECT date, sport, feedback, mood_after
        FROM activities
        WHERE date BETWEEN :start_date AND :end_date
        ORDER BY date, id
        """,
        {"start_date": start_date, "end_date": end_date}
    )

    month_hobbies = fetch_data(
        """
        SELECT date, hobby, feedback, mood_after
        FROM hobbies
        WHERE date BETWEEN :start_date AND :end_date
        ORDER BY date, id
        """,
        {"start_date": start_date, "end_date": end_date}
    )

    activities_by_day = {}
    for _, activity in month_sports.iterrows():
        activity_date = date.fromisoformat(str(activity["date"])[:10])
        activities_by_day.setdefault(activity_date, []).append(
            (
                str(activity["sport"]),
                "sport",
                activity["feedback"],
                activity["mood_after"],
            )
        )

    for _, activity in month_hobbies.iterrows():
        activity_date = date.fromisoformat(str(activity["date"])[:10])
        activities_by_day.setdefault(activity_date, []).append(
            (
                str(activity["hobby"]),
                "hobby",
                activity["feedback"],
                activity["mood_after"],
            )
        )

    activity_styles = []

    for activity_date, activities in activities_by_day.items():
        for index, (activity_name, _, _, _) in enumerate(activities):
            detail_key = (
                f"calendar_activity_detail_{activity_date.isoformat()}_{index}"
            )
            color = activity_color(activity_name)
            background_color = activity_background_color(activity_name)
            activity_styles.append(
                f".st-key-{detail_key} {{ "
                f"border: 1px solid {color}; border-radius: 0.5rem; "
                f"padding: 0.125rem 0.25rem; "
                f"background-color: {background_color}; color: #000; "
                "} "
                f".st-key-{detail_key} p {{ "
                "color: #000 !important; font-size: 0.75rem; "
                "margin: 0; }"
            )

    if activity_styles:
        st.html(
            f"<style>{''.join(activity_styles)}</style>"
        )

    if month_sports.empty and month_hobbies.empty:
        st.info("Für diesen Monat sind noch keine Aktivitäten eingetragen.")

    def render_activity_detail(day: date, index: int, activity) -> None:
        activity_name, activity_type, feedback, mood_after = activity
        detail_key = (
            f"calendar_activity_detail_{day.isoformat()}_{index}"
        )
        with st.container(
            key=detail_key,
            horizontal=True,
            gap="xxsmall",
            vertical_alignment="center",
        ):
            st.markdown(
                f":material/{activity_icon(activity_type)}: {activity_name}"
            )
            marker_svg = feedback_icon_svg(feedback)
            mood_icon = mood_marker(mood_after)
            if marker_svg or mood_icon:
                with st.container(
                    horizontal=True,
                    gap="xxsmall",
                    vertical_alignment="center",
                ):
                    if marker_svg:
                        st.image(
                            marker_svg,
                            width=16,
                            alt=feedback_label(feedback),
                        )
                    if mood_icon:
                        st.markdown(mood_icon)

    def render_dashboard_day(day: date, is_selected_month: bool) -> None:
        if not is_selected_month:
            return
        day_activities = activities_by_day.get(day, [])
        if not day_activities:
            return

        visible_activities = day_activities[
            :MAX_VISIBLE_CALENDAR_ACTIVITIES
        ]
        for index, activity in enumerate(visible_activities):
            activity_name, activity_type, feedback, mood_after = activity
            color = activity_color(activity_name)
            background_color = activity_background_color(activity_name)
            activity_type_label = (
                "Sport" if activity_type == "sport" else "Hobby"
            )
            symbol_style = (
                "display:inline-block;font-family:'Material Symbols Rounded';"
                "font-weight:400;user-select:none;vertical-align:bottom;"
                "white-space:nowrap;overflow-wrap:normal;"
            )
            feedback_icon = feedback_icon_svg(feedback, size=14)
            activity_label = " ".join(
                part
                for part in (
                    f'<span role="img" '
                    f'aria-label="{activity_type_label}" '
                    f'style="{symbol_style}">'
                    f"{activity_icon(activity_type)}</span>",
                    escape(activity_name),
                    feedback_icon,
                    mood_marker(mood_after),
                )
                if part
            )
            st.markdown(
                f'<span style="display:inline-block;box-sizing:border-box;'
                f'max-width:100%;border:1px solid {color};'
                f'border-radius:0.5rem;padding:0.125rem 0.25rem;'
                f'background-color:{background_color};color:#000;'
                "font-size:0.7rem;font-weight:500;line-height:1.1;"
                f'overflow-wrap:anywhere;">{activity_label}</span>',
                unsafe_allow_html=True,
            )

        overflow_activities = day_activities[
            MAX_VISIBLE_CALENDAR_ACTIVITIES:
        ]
        if overflow_activities:
            overflow_count = len(overflow_activities)
            with st.popover(
                f"+{overflow_count}",
                icon=":material/more_horiz:",
                help=f"{overflow_count} weitere Aktivitäten anzeigen",
                width="stretch",
                wrap=False,
                size="small",
                key=f"calendar_activity_overflow_{day.isoformat()}",
            ):
                st.caption(f"Weitere Aktivitäten · {day:%d.%m.%Y}")
                for index, activity in enumerate(
                    overflow_activities,
                    start=MAX_VISIBLE_CALENDAR_ACTIVITIES,
                ):
                    render_activity_detail(day, index, activity)

    render_month_calendar(
        selected_year,
        selected_month,
        "calendar_day",
        day_content=render_dashboard_day,
        day_label_suffix=lambda day: (
            ":small[🩸]" if day in period_days else ""
        ),
        day_height=136,
    )

    mood_entries = fetch_data(
        """
        SELECT date, sport AS activity, mood_after
        FROM activities
        WHERE mood_after IN ('worse', 'neutral', 'better')
        UNION ALL
        SELECT date, hobby AS activity, mood_after
        FROM hobbies
        WHERE mood_after IN ('worse', 'neutral', 'better')
        """
    )

    st.subheader(
        "Mood nach Zyklusphase und Aktivität",
        icon=":material/mood:",
    )

    if mood_entries.empty or periods.empty:
        st.info("Für die Heatmap fehlen Mood- oder Zyklusdaten.")
    else:
        cycle_starts = [
            date.fromisoformat(str(start_date)[:10])
            for start_date in periods["start_date"]
        ]
        heatmap_data = build_mood_heatmap_data(
            mood_entries,
            cycle_starts,
            cycle_length,
            period_duration,
        )

        if heatmap_data.empty:
            st.info("Für die Heatmap fehlen Mood-Einträge mit Zykluszuordnung.")
        else:
            heatmap_long = (
                heatmap_data.rename_axis("Zyklusphase")
                .reset_index()
                .melt(
                    id_vars="Zyklusphase",
                    var_name="Aktivität",
                    value_name="Mood",
                )
                .dropna(subset=["Mood"])
            )
            with st.container(horizontal=True, gap="small"):
                st.badge(
                    "Schlechter · −1",
                    icon=":material/sentiment_dissatisfied:",
                    color="red",
                )
                st.badge(
                    "Neutral · 0",
                    icon=":material/sentiment_neutral:",
                    color="gray",
                )
                st.badge(
                    "Besser · +1",
                    icon=":material/sentiment_satisfied:",
                    color="green",
                )
            st.caption("Die Zellen zeigen die durchschnittlichen Stimmung nach der jeweiligen Aktivität.")
            st.echarts_chart(
                {
                    "tooltip": {
                        "trigger": "item",
                        "valueFormatter": "%.1f",
                    },
                    "grid": {
                        "left": "3%",
                        "right": "6%",
                        "bottom": "12%",
                        "top": "6%",
                        "containLabel": True,
                    },
                    "dataset": {"source": heatmap_long},
                    "xAxis": {
                        "type": "category",
                        "name": "Aktivität",
                        "data": heatmap_long["Aktivität"].drop_duplicates().tolist(),
                        "axisLabel": {
                            "rotate": 25,
                            "fontSize": 13,
                            "fontWeight": "bold",
                        },
                    },
                    "yAxis": {
                        "type": "category",
                        "name": "Zyklusphase",
                        "axisLabel": {
                            "fontSize": 13,
                            "fontWeight": "bold",
                        },
                        "data": [
                            phase
                            for phase in heatmap_data.index
                            if phase in heatmap_long["Zyklusphase"].values
                        ],
                    },
                    "visualMap": {
                        "type": "continuous",
                        "min": -1,
                        "max": 1,
                        "dimension": 2,
                        "show": False,
                        "inRange": {
                            "color": ["#D9B6B0", "#D8D6CB", "#B7CCBB"],
                        },
                    },
                    "series": [
                        {
                            "type": "heatmap",
                            "encode": {
                                "x": "Aktivität",
                                "y": "Zyklusphase",
                                "value": "Mood",
                                "tooltip": [
                                    "Zyklusphase",
                                    "Aktivität",
                                    "Mood",
                                ],
                            },
                            "label": {"show": False},
                            "itemStyle": {
                                "borderColor": "#F1EEE5",
                                "borderWidth": 3,
                                "borderRadius": 6,
                            },
                            "emphasis": {
                                "itemStyle": {
                                    "shadowBlur": 12,
                                    "shadowColor": "rgba(60, 80, 65, 0.16)",
                                }
                            },
                        }
                    ],
                },
                height=420,
                alt=(
                    "Durchschnittlicher Mood je Aktivität und Zyklusphase; "
                    "schlechter ist rot, neutral beige-grau, besser salbeigrün."
                ),
            )
