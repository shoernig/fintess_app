import streamlit as st
from datetime import date
from src.database import execute_query, fetch_data 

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

        submitted = st.form_submit_button(
            "Aktivität speichern"
        )

        if submitted:
            execute_query("""
                INSERT INTO hobbies
                (date, hobby, duration, notes)
                VALUES (:date, :hobby, :duration, :notes)
            """, {
                "date": selected_date,
                "hobby": hobby,
                "duration": duration,
                "notes": notes,
            })

            st.success("Aktivität erfolgreich gespeichert!")

    st.subheader("Deine Aktivitäten")

    df = fetch_data(
        "SELECT * FROM hobbies ORDER BY date DESC, id DESC"
    )

    if not df.empty:

        table_df = df.copy()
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

        st.divider()

    