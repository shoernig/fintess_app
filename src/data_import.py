import sqlite3

import streamlit as st
from sqlalchemy.exc import SQLAlchemyError
from streamlit.errors import StreamlitSecretNotFoundError

from src.migrate_database import load_source_rows_from_bytes, migrate_rows


def data_import_page() -> None:
    st.title("Datenimport", icon=":material/upload_file:")
    st.caption("Eine vorhandene lokale Datenbank einmalig übernehmen.")
    st.warning(
        "Die ausgewählte SQLite-Datei wird an die App übertragen und nach "
        "Supabase importiert. Der Import bricht ab, falls die Zieltabelle "
        "bereits Daten enthält.",
        title="Persönliche Daten",
    )

    with st.form("sqlite_import_form"):
        uploaded_file = st.file_uploader(
            "Lokale Fitness-Datenbank auswählen",
            type=["db", "sqlite", "sqlite3"],
            key="sqlite_database_upload",
        )
        confirmed = st.checkbox(
            "Ich bestätige den einmaligen Import dieser Daten nach Supabase."
        )
        submitted = st.form_submit_button(
            "Datenbank importieren",
            type="primary",
            icon=":material/upload_file:",
            width="stretch",
        )

    if not submitted:
        return
    if uploaded_file is None:
        st.error("Bitte wähle zuerst eine SQLite-Datenbankdatei aus.")
        return
    if not confirmed:
        st.error("Bitte bestätige den Import, bevor du fortfährst.")
        return

    try:
        table_rows = load_source_rows_from_bytes(uploaded_file.getvalue())
        database_url = st.secrets["connections"]["supabase"]["url"]
        imported_rows = migrate_rows(table_rows, database_url)
    except (sqlite3.DatabaseError, RuntimeError, ValueError) as error:
        st.error(f"Import abgebrochen: {error}")
        return
    except (KeyError, StreamlitSecretNotFoundError):
        st.error(
            "Die Supabase-Verbindung fehlt in den Streamlit Secrets.",
            title="Konfiguration erforderlich",
        )
        return
    except SQLAlchemyError as error:
        st.error(f"Der Supabase-Import ist fehlgeschlagen: {error}")
        return

    st.success("Der Import wurde abgeschlossen.")
    st.write(
        {
            table: row_count
            for table, row_count in imported_rows.items()
        }
    )
