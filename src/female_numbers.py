import streamlit as st
import pandas as pd
from datetime import date, timedelta

from src.calendar_view import (
    calendar_day_key,
    month_calendar_days,
    render_calendar_controls,
    render_month_calendar,
)
from src.database import execute_query, fetch_data


def delete_period_entry(entry_ids):
    click = st.session_state.get("period_delete_action")
    if click is None:
        return

    period_id = int(entry_ids[click.row])
    execute_query(
        "DELETE FROM periods WHERE id = :id",
        {"id": period_id}
    )
    st.session_state.pop("period_to_edit", None)


def update_period_entry(
    period_id: int,
    start_date: date,
    end_date: date | None,
) -> bool:
    if end_date is not None and end_date < start_date:
        return False

    execute_query(
        """
        UPDATE periods
        SET start_date = :start_date, end_date = :end_date
        WHERE id = :id
        """,
        {
            "id": period_id,
            "start_date": start_date,
            "end_date": end_date,
        },
    )
    return True


def female_stuff():

    st.title("Zyklus & Periode", icon=":material/calendar_month:")
    st.caption("Zyklusdaten, Perioden und persönliche Einstellungen verwalten.")

    # --------------------------------------------------
    # ZYKLUS-EINSTELLUNGEN
    # --------------------------------------------------

    st.subheader(
        "Zykluseinstellungen",
        icon=":material/settings:",
    )

    settings = fetch_data(
        "SELECT key, value FROM cycle_settings"
    )
    saved_settings = (
        dict(zip(settings["key"], settings["value"]))
        if not settings.empty
        else {}
    )

    with st.form("cycle_settings_form"):
        col1, col2 = st.columns(2)

        with col1:
            cycle_length = st.number_input(
                "Zykluslänge in Tagen",
                min_value=21,
                max_value=40,
                value=int(saved_settings.get("cycle_length", 28))
            )

        with col2:
            period_duration = st.number_input(
                "Periodendauer in Tagen",
                min_value=2,
                max_value=10,
                value=int(saved_settings.get("period_duration", 5))
            )

        if st.form_submit_button(
            "Einstellungen speichern",
            type="primary",
            icon=":material/save:",
            width="stretch",
        ):
            execute_query(
                """
                INSERT INTO cycle_settings (key, value)
                VALUES (:key, :value)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                {"key": "cycle_length", "value": int(cycle_length)}
            )
            execute_query(
                """
                INSERT INTO cycle_settings (key, value)
                VALUES (:key, :value)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                {"key": "period_duration", "value": int(period_duration)}
            )
            st.success("Zykluseinstellungen wurden gespeichert!")
            st.rerun()

    st.divider()

    # --------------------------------------------------
    # PERIODE EINTRAGEN
    # --------------------------------------------------

    st.subheader("Periode eintragen", icon=":material/water_drop:")

    with st.form("period_form"):

        start_date = st.date_input(
            "Erster Tag der Periode",
            value=date.today()
        )

        end_date = st.date_input(
            "Letzter Tag der Periode",
            value=date.today() + timedelta(days=4)
        )

        submitted = st.form_submit_button(
            "Periode speichern",
            type="primary",
            icon=":material/save:",
            width="stretch",
        )

        if submitted:

            if end_date < start_date:
                st.error(
                    "Das Enddatum darf nicht vor dem Startdatum liegen."
                )

            else:
                execute_query(
                    """
                    INSERT INTO periods (start_date, end_date)
                    VALUES (:start_date, :end_date)
                    """,
                    {"start_date": start_date, "end_date": end_date}
                )

                st.success("Periode wurde gespeichert!")
                st.rerun()

    st.divider()

    # --------------------------------------------------
    # GESPEICHERTE PERIODEN LADEN
    # --------------------------------------------------

    periods = fetch_data("""
        SELECT id, start_date, end_date
        FROM periods
        ORDER BY start_date DESC, id DESC
    """)

    st.subheader(
        "Periodeneinträge",
        icon=":material/edit_calendar:",
    )

    if periods.empty:
        st.info(
            "Es sind noch keine Perioden eingetragen. "
            "Neue Einträge kannst du oben speichern."
        )
        return

    periods_table = periods[["id", "start_date", "end_date"]].copy()
    periods_table["start_date"] = periods_table["start_date"].map(
        lambda value: date.fromisoformat(str(value)[:10]).strftime("%d.%m.%Y")
    )
    periods_table["end_date"] = periods_table["end_date"].map(
        lambda value: (
            date.fromisoformat(str(value)[:10]).strftime("%d.%m.%Y")
            if pd.notna(value)
            else "Nicht angegeben"
        )
    )
    periods_table["delete"] = ":material/delete:"

    st.dataframe(
        periods_table,
        hide_index=True,
        column_config={
            "id": st.column_config.NumberColumn("Nr.", format="%d"),
            "start_date": st.column_config.TextColumn("Beginn"),
            "end_date": st.column_config.TextColumn("Ende"),
            "delete": st.column_config.ButtonColumn(
                "Löschen",
                help="Diese Periodenaufzeichnung löschen",
                type="tertiary",
                on_click=delete_period_entry,
                args=(tuple(periods["id"].astype(int)),),
                key="period_delete_action",
            ),
        },
        alt="Gespeicherte Perioden mit Start- und Enddatum und Löschen-Schaltflächen",
    )

    period_labels = {}
    for _, period in periods.iterrows():
        period_id = int(period["id"])
        period_start = date.fromisoformat(str(period["start_date"])[:10])
        period_end = (
            date.fromisoformat(str(period["end_date"])[:10])
            if pd.notna(period["end_date"])
            else None
        )
        end_label = (
            period_end.strftime("%d.%m.%Y")
            if period_end is not None
            else "Nicht angegeben"
        )
        period_labels[period_id] = (
            f"{period_start.strftime('%d.%m.%Y')} – {end_label} (Nr. {period_id})"
        )

    selected_period_id = st.selectbox(
        "Eintrag zum Ändern auswählen",
        options=list(period_labels),
        format_func=period_labels.__getitem__,
        key="period_to_edit",
    )
    selected_period = periods.loc[
        periods["id"].astype(int) == selected_period_id
    ].iloc[0]
    selected_start = date.fromisoformat(
        str(selected_period["start_date"])[:10]
    )
    selected_end = (
        date.fromisoformat(str(selected_period["end_date"])[:10])
        if pd.notna(selected_period["end_date"])
        else None
    )

    with st.form(f"period_edit_form_{selected_period_id}"):
        edited_start = st.date_input(
            "Erster Tag der Periode",
            value=selected_start,
            format="DD.MM.YYYY",
            key=f"period_start_{selected_period_id}",
        )
        has_end_date = st.checkbox(
            "Enddatum ist eingetragen",
            value=selected_end is not None,
            key=f"period_has_end_{selected_period_id}",
        )
        edited_end = st.date_input(
            "Letzter Tag der Periode",
            value=selected_end or selected_start,
            format="DD.MM.YYYY",
            key=f"period_end_{selected_period_id}",
        )
        edit_submitted = st.form_submit_button(
            "Änderungen speichern",
            type="primary",
            icon=":material/save:",
            width="stretch",
        )

    if edit_submitted:
        new_end = edited_end if has_end_date else None
        if not update_period_entry(
            selected_period_id,
            edited_start,
            new_end,
        ):
            st.error("Das Enddatum darf nicht vor dem Startdatum liegen.")
        else:
            st.success("Der Periodeneintrag wurde aktualisiert.")
            st.rerun()

    st.divider()

    # --------------------------------------------------
    # LETZTE PERIODE
    # --------------------------------------------------

    last_period = periods.iloc[0]

    last_period_start = date.fromisoformat(
        str(last_period["start_date"])[:10]
    )

    if pd.notna(last_period["end_date"]):

        last_period_end = date.fromisoformat(
            str(last_period["end_date"])[:10]
        )

    else:

        last_period_end = (
            last_period_start
            + timedelta(days=period_duration - 1)
        )

    today = date.today()

    # --------------------------------------------------
    # ZYKLUSBERECHNUNGEN
    # --------------------------------------------------

    next_period = (
        last_period_start
        + timedelta(days=int(cycle_length))
    )

    ovulation = (
        last_period_start
        + timedelta(days=int(cycle_length) - 14)
    )

    fertile_start = ovulation - timedelta(days=5)
    fertile_end = ovulation + timedelta(days=1)

    cycle_day = (
        (today - last_period_start).days
        % int(cycle_length)
    ) + 1

    # --------------------------------------------------
    # AKTUELLER ZYKLUS
    # --------------------------------------------------

    st.subheader(
        "Dein aktueller Zyklus",
        icon=":material/monitor_heart:",
    )

    with st.container(horizontal=True):
        st.metric(
            "Zyklustag",
            cycle_day,
            border=True,
        )
        st.metric(
            "Nächste Periode",
            next_period.strftime("%d.%m.%Y"),
            border=True,
        )
        st.metric(
            "Eisprung (geschätzt)",
            ovulation.strftime("%d.%m.%Y"),
            border=True,
        )

    st.divider()

    # --------------------------------------------------
    # KALENDERANSICHT
    # --------------------------------------------------

    st.subheader("Zykluskalender", icon=":material/calendar_month:")

    year, month = render_calendar_controls(
        range(today.year - 1, today.year + 3),
        today.year,
        today.month,
        "period_calendar",
    )

    period_calendar_days = month_calendar_days(year, month)
    period_calendar_styles = []
    for day in period_calendar_days:
        selector = (
            ".st-key-"
            f"{calendar_day_key('period_calendar_day', day)}"
        )
        declarations = []
        day_text_color = None

        cycle_day_number = (
            (day - last_period_start).days % int(cycle_length)
        )
        if cycle_day_number < int(period_duration):
            declarations.append("background-color: #f7b6c2")
            day_text_color = "#651b2b"

        if fertile_start <= day <= fertile_end:
            declarations.append("background-color: #c9e8d0")
            day_text_color = "#174b2b"

        if day == ovulation:
            declarations.extend(
                ("background-color: #a9d8bd", "border: 2px solid #28734b")
            )
            day_text_color = "#123d26"

        if day.month != month:
            declarations.append("opacity: 0.3")

        if day == today:
            declarations.append("outline: 2px solid #4385e8")

        if declarations:
            period_calendar_styles.append(
                f"{selector} {{ {'; '.join(declarations)}; }}"
            )
        if day_text_color is not None:
            period_calendar_styles.append(
                f"{selector} p {{ color: {day_text_color} !important; }}"
            )

    if period_calendar_styles:
        st.html(f"<style>{''.join(period_calendar_styles)}</style>")

    render_month_calendar(year, month, "period_calendar_day")

    with st.container(horizontal=True, gap="small"):
        st.badge("Periode", icon=":material/water_drop:", color="red")
        st.badge(
            "Fruchtbare Tage",
            icon=":material/spa:",
            color="green",
        )
        st.badge("Eisprung", icon=":material/star:", color="violet")
        st.badge("Heute", icon=":material/today:", color="blue")

    st.caption(
        f"Geschätzter Eisprung: {ovulation:%d.%m.%Y} · "
        f"Nächste Periode: {next_period:%d.%m.%Y}"
    )

    st.divider()

    # --------------------------------------------------
    # HINWEIS
    # --------------------------------------------------

    st.caption(
        "Hinweis: Eisprung und fruchtbare Tage sind Schätzungen. "
        "Auch bei einem regelmäßigen Zyklus können sie variieren. "
        "Der Kalender eignet sich nicht zur sicheren Verhütung."
    )