import calendar
from collections.abc import Callable, Sequence
from datetime import date

import streamlit as st


MONTH_NAMES = (
    "Januar",
    "Februar",
    "März",
    "April",
    "Mai",
    "Juni",
    "Juli",
    "August",
    "September",
    "Oktober",
    "November",
    "Dezember",
)

WEEKDAY_NAMES = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")


def month_calendar_days(year: int, month: int) -> list[date]:
    weeks = calendar.Calendar(firstweekday=0).monthdatescalendar(year, month)
    return [day for week in weeks for day in week]


def calendar_day_key(key_prefix: str, day: date) -> str:
    return f"{key_prefix}_{day.isoformat()}"


def render_calendar_controls(
    year_options: Sequence[int],
    default_year: int,
    default_month: int,
    key_prefix: str,
) -> tuple[int, int]:
    year_col, month_col = st.columns(2)
    with year_col:
        selected_year = st.selectbox(
            "Jahr",
            year_options,
            index=year_options.index(default_year),
            key=f"{key_prefix}_year",
        )
    with month_col:
        selected_month = st.selectbox(
            "Monat",
            range(1, 13),
            index=default_month - 1,
            format_func=lambda value: MONTH_NAMES[value - 1],
            key=f"{key_prefix}_month",
        )
    return selected_year, selected_month


def render_month_calendar(
    year: int,
    month: int,
    key_prefix: str,
    day_content: Callable[[date, bool], None] | None = None,
    day_label_suffix: Callable[[date], str] | None = None,
    day_height: int | None = None,
) -> None:
    st.markdown(f"### {MONTH_NAMES[month - 1]} {year}")

    weekday_grid = st.grid(7, min_column_width=36, gap="xxsmall")
    for weekday in WEEKDAY_NAMES:
        weekday_grid.markdown(f"**{weekday}**")

    weeks = calendar.Calendar(firstweekday=0).monthdatescalendar(year, month)
    for week in weeks:
        day_grid = st.grid(7, min_column_width=36, gap="xxsmall")
        for day in week:
            is_selected_month = day.month == month
            with day_grid.cell():
                with st.container(
                    key=calendar_day_key(key_prefix, day),
                    border=True,
                    gap="xxsmall",
                    height=day_height if day_height is not None else "content",
                ):
                    day_label = (
                        f"**{day.day}**"
                        if is_selected_month
                        else f":gray[{day.day}]"
                    )
                    if day_label_suffix is not None:
                        suffix = day_label_suffix(day)
                        if suffix:
                            day_label += f" {suffix}"
                    st.markdown(day_label)
                    if day_content is not None:
                        day_content(day, is_selected_month)
