import calendar
import colorsys
import hashlib
from datetime import date, timedelta

import streamlit as st

from src.activity_feedback import (
    feedback_icon_svg,
    feedback_label,
    render_feedback_legend,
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
        LIMIT 1
    """)

    settings = fetch_data(
        "SELECT key, value FROM cycle_settings"
    )
    saved_settings = (
        dict(zip(settings["key"], settings["value"]))
        if not settings.empty
        else {}
    )

    if not periods.empty:
        last_period_start = date.fromisoformat(
            str(periods.iloc[0]["start_date"])[:10]
        )

        if today >= last_period_start:
            cycle_length = int(saved_settings.get("cycle_length", 28))
            period_duration = int(saved_settings.get("period_duration", 5))
            cycle_day = (
                (today - last_period_start).days % cycle_length
            ) + 1

            ovulation_day = cycle_length - 13
            fertile_start = ovulation_day - 5
            fertile_end = ovulation_day + 1

            if cycle_day <= period_duration:
                cycle_phase = "Menstruation"
            elif cycle_day == ovulation_day:
                cycle_phase = "Eisprung"
            elif fertile_start <= cycle_day <= fertile_end:
                cycle_phase = "Fruchtbare Tage"
            elif cycle_day < fertile_start:
                cycle_phase = "Follikelphase"
            else:
                cycle_phase = "Lutealphase"

            cycle_help = f"Zyklustag {cycle_day} von {cycle_length}"

    st.subheader("Heute")

    col1, col2, col3 = st.columns(3)

    col1.metric("Kalorienaufnahme", f"{calories:.0f} kcal")
    col2.metric("Protein", f"{protein:.1f} g")
    col3.metric(
        "Aktuelle Zyklusphase",
        cycle_phase,
        help=cycle_help
    )

    st.divider()

    st.subheader("Aktivitäten im Kalender")
    render_feedback_legend()

    months = [
        "Januar", "Februar", "März", "April", "Mai", "Juni",
        "Juli", "August", "September", "Oktober", "November", "Dezember"
    ]

    year_data = fetch_data(
        "SELECT DISTINCT EXTRACT(YEAR FROM date)::INTEGER AS year "
        "FROM activities"
    )
    years = {today.year, today.year + 1}
    years.update(int(year) for year in year_data["year"].dropna())
    year_options = sorted(years)

    year_col, month_col = st.columns(2)
    with year_col:
        selected_year = st.selectbox(
            "Jahr",
            year_options,
            index=year_options.index(today.year),
            key="dashboard_activity_year"
        )
    with month_col:
        selected_month = st.selectbox(
            "Monat",
            range(1, 13),
            index=today.month - 1,
            format_func=lambda month: months[month - 1],
            key="dashboard_activity_month"
        )

    start_date = date(selected_year, selected_month, 1)
    end_date = date(
        selected_year,
        selected_month,
        calendar.monthrange(selected_year, selected_month)[1]
    )
    period_days = set()
    logged_periods = fetch_data(
        """
        SELECT start_date, COALESCE(end_date, start_date) AS end_date
        FROM periods
        WHERE start_date <= :end_date
          AND COALESCE(end_date, start_date) >= :start_date
        ORDER BY start_date
        """,
        {"end_date": end_date, "start_date": start_date}
    )
    for _, period in logged_periods.iterrows():
        period_start = max(
            date.fromisoformat(str(period["start_date"])[:10]),
            start_date
        )
        period_end = min(
            date.fromisoformat(str(period["end_date"])[:10]),
            end_date
        )
        period_days.update(
            period_start + timedelta(days=offset)
            for offset in range((period_end - period_start).days + 1)
        )

    month_sports = fetch_data(
        """
        SELECT date, sport, feedback
        FROM activities
        WHERE date BETWEEN :start_date AND :end_date
        ORDER BY date, id
        """,
        {"start_date": start_date, "end_date": end_date}
    )

    month_hobbies = fetch_data(
        """
        SELECT date, hobby, feedback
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
            (str(activity["sport"]), "sport", activity["feedback"])
        )

    for _, activity in month_hobbies.iterrows():
        activity_date = date.fromisoformat(str(activity["date"])[:10])
        activities_by_day.setdefault(activity_date, []).append(
            (str(activity["hobby"]), "hobby", activity["feedback"])
        )

    activity_styles = []
    calendar_weeks = calendar.Calendar(firstweekday=0).monthdatescalendar(
        selected_year,
        selected_month
    )
    calendar_day_styles = []
    for week in calendar_weeks:
        for day in week:
            day_key = f"calendar_day_{day.isoformat()}"
            calendar_day_styles.append(
                f".st-key-{day_key}[data-testid='stVerticalBlock'] "
                "{ padding: 2px 4px !important; }"
            )

    for activity_date, activities in activities_by_day.items():
        for index, (activity_name, _, _) in enumerate(activities):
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

    if activity_styles or calendar_day_styles:
        st.html(
            f"<style>{''.join(activity_styles + calendar_day_styles)}</style>"
        )

    if month_sports.empty and month_hobbies.empty:
        st.info("Für diesen Monat sind noch keine Aktivitäten eingetragen.")

    st.markdown(f"### {months[selected_month - 1]} {selected_year}")

    weekday_grid = st.grid(
        7,
        min_column_width=36,
        gap="xxsmall"
    )
    for weekday in ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]:
        weekday_grid.markdown(f"**{weekday}**")

    for week in calendar_weeks:
        day_grid = st.grid(
            7,
            min_column_width=36,
            gap="xxsmall"
        )
        for day in week:
            with day_grid.cell():
                with st.container(
                    key=f"calendar_day_{day.isoformat()}",
                    border=True
                ):
                    if day.month == selected_month:
                        day_label = f"**{day.day}**"
                        if day in period_days:
                            day_label += " :small[🩸]"
                        st.markdown(day_label)
                        for index, (
                            activity_name,
                            activity_type,
                            feedback,
                        ) in enumerate(
                            activities_by_day.get(day, [])
                        ):
                            activity_key = (
                                f"calendar_activity_{day.isoformat()}_{index}"
                            )
                            with st.container(key=activity_key):
                                st.markdown(
                                    f":material/{activity_icon(activity_type, activity_name)}:  \n"
                                    f"{activity_name}"
                                )
                                marker_svg = feedback_icon_svg(feedback)
                                if marker_svg:
                                    st.image(
                                        marker_svg,
                                        width=16,
                                        alt=feedback_label(feedback),
                                    )
