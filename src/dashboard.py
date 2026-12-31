import calendar
import colorsys
import hashlib
from datetime import date, timedelta

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from matplotlib.colors import LinearSegmentedColormap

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


def activity_icon(activity_type, activity_name):
    if activity_type == "sport":
        return "fitness_center"

    name = activity_name.casefold()
    if any(word in name for word in ("geige", "gitarre", "klavier", "musik", "singen")):
        return "music_note"
    if any(word in name for word in ("malen", "kunst", "zeichnen", "basteln")):
        return "brush"
    return "interests"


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

    st.title("📊 Fitness Dashboard")

    today = date.today()

    nutrition = fetch_data(
        "SELECT * FROM nutrition WHERE date = :date",
        {"date": today}
    )

    calories = nutrition["calories"].sum() if not nutrition.empty else 0
    protein = nutrition["protein"].sum() if not nutrition.empty else 0

    cycle_phase = "Nicht verfügbar"
    cycle_help = "Noch keine Periode eingetragen."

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

    col2, col3 = st.columns(2)

    #col1.metric("Kalorienaufnahme", f"{calories:.0f} kcal")
    col2.metric("Protein", f"{protein:.1f} g")
    col3.metric(
        "Aktuelle Zyklusphase",
        cycle_phase,
        help=cycle_help
    )

    st.divider()

    st.subheader("Aktivitäten im Kalender")
    render_feedback_legend()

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
            activity_key = f"calendar_activity_{activity_date.isoformat()}_{index}"
            color = activity_color(activity_name)
            background_color = activity_background_color(activity_name)
            activity_styles.append(
                f".st-key-{activity_key} {{ "
                f"border: 2px solid {color}; border-radius: 0.5rem; "
                f"padding: 0.125rem 0.1rem; "
                f"background-color: {background_color}; color: #000; "
                "} "
                f".st-key-{activity_key} p {{ "
                "color: #000 !important; font-size: 0.75rem; "
                "overflow-wrap: anywhere; }"
            )

    if activity_styles:
        st.html(
            f"<style>{''.join(activity_styles)}</style>"
        )

    if month_sports.empty and month_hobbies.empty:
        st.info("Für diesen Monat sind noch keine Aktivitäten eingetragen.")

    def render_dashboard_day(day: date, is_selected_month: bool) -> None:
        if not is_selected_month:
            return
        for index, (
            activity_name,
            activity_type,
            feedback,
            mood_after,
        ) in enumerate(activities_by_day.get(day, [])):
            activity_key = (
                f"calendar_activity_{day.isoformat()}_{index}"
            )
            with st.container(key=activity_key):
                st.markdown(
                    f":material/{activity_icon(activity_type, activity_name)}:  \n"
                    f"{activity_name}"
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

    render_month_calendar(
        selected_year,
        selected_month,
        "calendar_day",
        day_content=render_dashboard_day,
        day_label_suffix=lambda day: (
            ":small[🩸]" if day in period_days else ""
        ),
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

    st.subheader("Mood nach Zyklusphase und Aktivität")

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
            fig, ax = plt.subplots(figsize=(9, 5))
            mood_cmap = LinearSegmentedColormap.from_list(
                "mood",
                ["#E57373", "#BDBDBD", "#66BB6A"],
            )
            image = ax.imshow(
                heatmap_data,
                cmap=mood_cmap,
                vmin=-1,
                vmax=1,
                aspect="auto",
            )

            ax.set_xticks(range(len(heatmap_data.columns)))
            ax.set_xticklabels(
                heatmap_data.columns,
                rotation=45,
                ha="right",
            )
            ax.set_yticks(range(len(heatmap_data.index)))
            ax.set_yticklabels(heatmap_data.index)

            for row in range(len(heatmap_data.index)):
                for column in range(len(heatmap_data.columns)):
                    value = heatmap_data.iloc[row, column]
                    if pd.notna(value):
                        ax.text(
                            column,
                            row,
                            f"{value:.1f}",
                            ha="center",
                            va="center",
                            color="#111111",
                        )

            ax.set_title("Mood nach Zyklusphase und Aktivität")
            ax.set_xlabel("Aktivität")
            ax.set_ylabel("Zyklusphase")
            colorbar = fig.colorbar(image, ax=ax, ticks=[-1, 0, 1])
            colorbar.set_label("Mood")
            colorbar.ax.set_yticklabels(
                ["Schlechter", "Neutral", "Besser"]
            )
            fig.tight_layout()
            st.caption("Mood-Skala: schlechter = -1, neutral = 0, besser = 1.")
            st.pyplot(
                fig,
                alt=(
                    "Durchschnittlicher Mood nach Zyklusphase und "
                    "Aktivität; schlechter rot, neutral grau, besser grün."
                ),
            )
            plt.close(fig)
