import streamlit as st

from datetime import date
from src.database import execute_query, fetch_data
from src.calories import SPORTS, estimate_activity_calories
from src.activity_feedback import (
    FEEDBACK_INPUT_LABEL_BY_VALUE,
    FEEDBACK_LABEL_TO_VALUE,
    MOOD_INPUT_LABEL_BY_VALUE,
    MOOD_LABEL_TO_VALUE,
    feedback_label,
    mood_label,
    render_feedback_editor,
    render_feedback_legend,
)


def delete_activity(entry_ids):
    click = st.session_state.get("activity_delete_action")
    if click is None:
        return

    activity_id = int(entry_ids[click.row])
    execute_query(
        "DELETE FROM activities WHERE id = :id",
        {"id": activity_id}
    )


def activity_page():

    st.title("Training", icon=":material/fitness_center:")
    st.caption("Aktivitäten, Trainingsdauer und dein Feedback an einem Ort.")
    render_feedback_legend()

    st.subheader("Aktivität hinzufügen", icon=":material/add_circle:")

    with st.form("activity_form"):

        selected_date = st.date_input(
            "Datum",
            date.today()
        )

        sport = st.selectbox(
            "Sportart",
            list(SPORTS.keys())
        )

        intensity = st.selectbox(
            "Intensität",
            ["normal", "intensiv"]
        )

        weight = st.number_input(
            "Körpergewicht (kg)",
            min_value=30.0,
            max_value=250.0,
            value=80.0,
            step=0.5
        )

        duration = st.number_input(
            "Trainingsdauer (Minuten)",
            min_value=1,
            value=60
        )

        notes = st.text_area("Notizen")
        feedback_choice = st.segmented_control(
            "Wie lief es?",
            options=list(FEEDBACK_LABEL_TO_VALUE),
            format_func=FEEDBACK_INPUT_LABEL_BY_VALUE.__getitem__,
            default="Keine Angabe",
            required=True,
            key="activity_feedback",
            width="stretch",
            wrap=True,
        )
        mood_after_choice = st.segmented_control(
            "Stimmung danach",
            options=list(MOOD_LABEL_TO_VALUE),
            format_func=MOOD_INPUT_LABEL_BY_VALUE.__getitem__,
            default="Keine Angabe",
            required=True,
            key="activity_mood_after",
            width="stretch",
            wrap=True,
        )

        submitted = st.form_submit_button(
            "Kalorienverbrauch berechnen & speichern",
            type="primary",
            icon=":material/save:",
            width="stretch",
        )

        if submitted:

            feedback = FEEDBACK_LABEL_TO_VALUE.get(feedback_choice)
            mood_after = MOOD_LABEL_TO_VALUE.get(mood_after_choice)
            if feedback is None or mood_after is None:
                st.error("Bitte wähle Feedback und Stimmung danach aus.")
                st.stop()

            calories = estimate_activity_calories(
                sport=sport,
                intensity=intensity,
                weight=weight,
                duration=duration
            )

            execute_query("""
                INSERT INTO activities
                (date, sport, duration, distance,
                calories_burned, notes, feedback, mood_after)
                VALUES (:date, :sport, :duration, :distance,
                        :calories_burned, :notes, :feedback, :mood_after)
            """, {
                "date": selected_date,
                "sport": sport,
                "duration": duration,
                "distance": 0,
                "calories_burned": calories,
                "notes": notes,
                "feedback": feedback,
                "mood_after": mood_after,
            })

            st.success(
                f"Aktivität gespeichert! Geschätzter Verbrauch: {calories} kcal"
            )

            st.rerun()

    st.divider()

    # =====================================
    # AKTIVITÄTEN
    # =====================================

    st.subheader("Deine Aktivitäten", icon=":material/history:")

    df = fetch_data(
        "SELECT * FROM activities ORDER BY date DESC, id DESC"
    )

    if not df.empty:

        table_df = df.copy()
        table_df["feedback"] = table_df["feedback"].map(feedback_label)
        table_df["mood_after"] = table_df["mood_after"].map(mood_label)
        table_df["delete"] = ":material/delete:"

        st.dataframe(
            table_df,
            hide_index=True,
            column_config={
                "delete": st.column_config.ButtonColumn(
                    "Löschen",
                    help="Aktivität löschen",
                    type="tertiary",
                    on_click=delete_activity,
                    args=(tuple(df["id"].astype(int)),),
                    key="activity_delete_action"
                )
            },
            alt="Gespeicherte sportliche Aktivitäten"
        )
        render_feedback_editor(df, "activities", "sport", "activity")

        st.divider()

        # =====================================
        # GESAMTÜBERSICHT
        # =====================================

        st.subheader(
            "Gesamtübersicht",
            icon=":material/insights:",
        )

        dates = sorted(
            df["date"].unique(),
            reverse=True
        )

        selected_overview_date = st.selectbox(
            "Datum auswählen",
            dates,
            key="overview_date"
        )

        # Daten für ausgewähltes Datum filtern
        daily_df = df[
            df["date"] == selected_overview_date
        ]

        # Trainingszeit für ausgewähltes Datum
        total_duration = daily_df["duration"].sum()

        # Kalorien für ausgewähltes Datum
        total_calories = daily_df["calories_burned"].sum()

        # Anzahl Aktivitäten
        total_activities = len(daily_df)

        with st.container(horizontal=True):
            st.metric(
                "Trainingszeit",
                f"{total_duration:.0f} Minuten",
                border=True,
            )
            st.metric(
                "Kalorienverbrauch",
                f"{total_calories:.0f} kcal",
                border=True,
            )
            st.metric(
                "Aktivitäten",
                f"{total_activities}",
                border=True,
            )

    else:

        st.info("Noch keine Aktivitäten vorhanden.")

   

    
