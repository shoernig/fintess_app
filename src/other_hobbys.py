import streamlit as st
from datetime import date
from src.database import execute_query, fetch_data 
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
        "DELETE FROM hobbies WHERE id = :id",
        {"id": activity_id}
    )

def hobbys():
    st.title("Hobbys & Kreativität", icon=":material/palette:")
    st.caption("Persönliche Interessen und kreative Zeit festhalten.")
    render_feedback_legend()
    st.subheader("Aktivität hinzufügen", icon=":material/add_circle:")

    with st.form("hobby_form"):
        selected_date = st.date_input(
            "Datum",
            date.today()
        )

        hobby = st.text_input("Hobby / Aktivität")

        duration = st.number_input(
            "Dauer (Minuten)",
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
            key="hobby_feedback",
            width="stretch",
            wrap=True,
        )
        mood_after_choice = st.segmented_control(
            "Stimmung danach",
            options=list(MOOD_LABEL_TO_VALUE),
            format_func=MOOD_INPUT_LABEL_BY_VALUE.__getitem__,
            default="Keine Angabe",
            required=True,
            key="hobby_mood_after",
            width="stretch",
            wrap=True,
        )

        submitted = st.form_submit_button(
            "Aktivität speichern",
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

            execute_query("""
                INSERT INTO hobbies
                (date, hobby, duration, notes, feedback, mood_after)
                VALUES (:date, :hobby, :duration, :notes, :feedback, :mood_after)
            """, {
                "date": selected_date,
                "hobby": hobby,
                "duration": duration,
                "notes": notes,
                "feedback": feedback,
                "mood_after": mood_after,
            })

            st.success("Aktivität erfolgreich gespeichert!")

    st.subheader("Deine Aktivitäten", icon=":material/history:")

    df = fetch_data(
        "SELECT * FROM hobbies ORDER BY date DESC, id DESC"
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
            alt="Gespeicherte Hobbys"
        )
        render_feedback_editor(df, "hobbies", "hobby", "hobby")

        st.divider()

    