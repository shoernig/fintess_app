import calendar
from datetime import date, timedelta
import streamlit as st

def show_cycle_calendar(period_start, cycle_length=28, period_duration=5):
    today = date.today()

    # Monat und Jahr auswählen
    col1, col2 = st.columns(2)
    with col1:
        year = st.selectbox("Jahr", range(today.year - 1, today.year + 3),
                            index=1)
    with col2:
        month = st.selectbox("Monat", range(1, 13),
                             index=today.month - 1,
                             format_func=lambda m: calendar.month_name[m])

    # Zyklusdaten berechnen
    ovulation = period_start + timedelta(days=cycle_length - 14)
    next_period = period_start + timedelta(days=cycle_length)
    fertile_start = ovulation - timedelta(days=5)
    fertile_end = ovulation + timedelta(days=1)

    # Kalenderdaten
    cal = calendar.Calendar(firstweekday=0)
    weeks = cal.monthdatescalendar(year, month)

    st.markdown("""
    <style>
    .cycle-day {
        min-height: 65px;
        padding: 8px 4px;
        border-radius: 9px;
        text-align: center;
        margin: 2px;
        font-size: 14px;
        border: 1px solid rgba(128,128,128,0.2);
    }
    .period { background-color: #f7b6c2; color: #651b2b; }
    .fertile { background-color: #c9e8d0; color: #174b2b; }
    .ovulation { background-color: #a9d8bd; color: #123d26; border: 2px solid #28734b; }
    .today { outline: 2px solid #4385e8; font-weight: bold; }
    .outside { opacity: 0.3; }
    </style>
    """, unsafe_allow_html=True)

    st.subheader(f"📅 {calendar.month_name[month]} {year}")

    # Wochentage
    cols = st.columns(7)
    for col, day in zip(cols, ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]):
        col.markdown(f"**{day}**")

    # Kalender
    for week in weeks:
        cols = st.columns(7)

        for col, day in zip(cols, week):
            css_class = "cycle-day"

            if day.month != month:
                css_class += " outside"

            # Periodentage über mehrere Zyklen berechnen
            cycle_day = (day - period_start).days % cycle_length

            if 0 <= cycle_day < period_duration:
                css_class += " period"

            # Fruchtbares Fenster
            if fertile_start <= day <= fertile_end:
                css_class += " fertile"

            # Eisprung
            if day == ovulation:
                css_class += " ovulation"

            # Heutiger Tag
            if day == today:
                css_class += " today"

            col.markdown(
                f'<div class="{css_class}">{day.day}</div>',
                unsafe_allow_html=True
            )

    st.markdown("""
    **Legende:**
    🩸 Periode · 🌸 Fruchtbare Tage · ⭐ Eisprung · 🔵 Heute
    """)

    st.caption(
        f"Geschätzter Eisprung: {ovulation.strftime('%d.%m.%Y')} | "
        f"Nächste Periode: {next_period.strftime('%d.%m.%Y')}"
    )