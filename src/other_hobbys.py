import streamlit as st
from datetime import date
from src.database import execute_query, fetch_data 
from src.activity_feedback import (
    FEEDBACK_INPUT_LABEL_BY_VALUE,
    FEEDBACK_LABEL_TO_VALUE,
    feedback_label,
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
    st.title("🎻🎨 Kreativität & Hobbys")
    render_feedback_legend()
    st.subheader("Aktivität hinzufügen")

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

        submitted = st.form_submit_button(
            "Aktivität speichern"
        )

        if submitted:
            feedback = FEEDBACK_LABEL_TO_VALUE.get(feedback_choice)
            if feedback is None:
                st.error("Bitte wähle eine Feedback-Option aus.")
                st.stop()

            execute_query("""
                INSERT INTO hobbies
                (date, hobby, duration, notes, feedback)
                VALUES (:date, :hobby, :duration, :notes, :feedback)
            """, {
                "date": selected_date,
                "hobby": hobby,
                "duration": duration,
                "notes": notes,
                "feedback": feedback,
            })

            st.success("Aktivität erfolgreich gespeichert!")

    st.subheader("Deine Aktivitäten")

    df = fetch_data(
        "SELECT * FROM hobbies ORDER BY date DESC, id DESC"
    )

    if not df.empty:

        table_df = df.copy()
        table_df["feedback"] = table_df["feedback"].map(feedback_label)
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

    