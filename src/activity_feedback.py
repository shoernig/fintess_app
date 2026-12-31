from datetime import date
from typing import Literal

import pandas as pd
import streamlit as st

from src.database import execute_query


FEEDBACK_LABEL_TO_VALUE = {
    "Keine Angabe": "none",
    "Gut gelaufen": "good",
    "Nicht gut gelaufen": "bad",
}

FEEDBACK_LABEL_BY_VALUE = {
    value: label
    for label, value in FEEDBACK_LABEL_TO_VALUE.items()
}

FEEDBACK_INPUT_LABEL_BY_VALUE = {
    "Keine Angabe": "Keine Angabe",
    "Gut gelaufen": "Gut gelaufen",
    "Nicht gut gelaufen": "Nicht gut gelaufen",
}

FEEDBACK_EDIT_LABEL_BY_VALUE = {
    "none": "Keine Angabe",
    "good": "Gut gelaufen",
    "bad": "Nicht gut gelaufen",
}

MOOD_LABEL_TO_VALUE = {
    "Keine Angabe": "none",
    "Schlechter": "worse",
    "Neutral": "neutral",
    "Besser": "better",
}

MOOD_LABEL_BY_VALUE = {
    "none": "Keine Angabe",
    "worse": "Schlechter",
    "neutral": "Neutral",
    "better": "Besser",
}

MOOD_INPUT_LABEL_BY_VALUE = {
    "Keine Angabe": "Keine Angabe",
    "Schlechter": "Schlechter",
    "Neutral": "Neutral",
    "Besser": "Besser",
}

MOOD_MARKER_BY_VALUE = {
    "worse": "🙁",
    "neutral": "😐",
    "better": "😊",
}

_FEEDBACK_ICON_DETAILS = {
    "good": (
        "Gut gelaufen",
        "#15803D",
        "M1 21h4V9H1v12zm22-11c0-1.1-.9-2-2-2h-6.31l.95-4.57.03-.32c0-.41-.17-.79-.44-1.06L14.17 1 7.59 7.59C7.22 7.95 7 8.45 7 9v10c0 1.1.9 2 2 2h9c.83 0 1.54-.5 1.84-1.22l3.02-7.05c.09-.23.14-.47.14-.73v-2z",
    ),
    "bad": (
        "Nicht gut gelaufen",
        "#B91C1C",
        "M15 3H6c-.83 0-1.54.5-1.84 1.22l-3.02 7.05c-.09.23-.14.47-.14.73v2c0 1.1.9 2 2 2h6.31l-.95 4.57-.03.32c0 .41.17.79.44 1.06L10.83 23l6.58-6.59c.37-.36.59-.86.59-1.41V5c0-1.1-.9-2-2-2zm4 0v12h4V3h-4z",
    ),
}


def feedback_label(value: object) -> str:
    if value is None:
        return FEEDBACK_LABEL_BY_VALUE["none"]
    return FEEDBACK_LABEL_BY_VALUE.get(str(value), f"Unbekannt ({value})")


def mood_label(value: object) -> str:
    if value is None:
        return MOOD_LABEL_BY_VALUE["none"]
    return MOOD_LABEL_BY_VALUE.get(str(value), f"Unbekannt ({value})")


def mood_marker(value: object) -> str:
    if not isinstance(value, str):
        return ""
    return MOOD_MARKER_BY_VALUE.get(value, "")


def feedback_icon_svg(value: object, *, size: int = 24) -> str:
    if not isinstance(value, str):
        return ""
    icon = _FEEDBACK_ICON_DETAILS.get(value)
    if icon is None:
        return ""

    label, color, path = icon
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" '
        f'height="{size}" viewBox="0 0 24 24" role="img" '
        f'aria-label="{label}">'
        f'<path fill="{color}" d="{path}"/></svg>'
    )


def render_feedback_legend() -> None:
    with st.container(horizontal=True, gap="small"):
        st.badge("Gut gelaufen", icon=":material/thumb_up:", color="green")
        st.badge("Nicht gut gelaufen", icon=":material/thumb_down:", color="red")
        st.badge(
            "Schlechter",
            icon=":material/sentiment_dissatisfied:",
            color="red",
        )
        st.badge(
            "Neutral",
            icon=":material/sentiment_neutral:",
            color="gray",
        )
        st.badge(
            "Besser",
            icon=":material/sentiment_satisfied:",
            color="green",
        )


def update_feedback(
    table_name: Literal["activities", "hobbies"],
    entry_id: int,
    feedback: str,
    mood_after: str,
) -> None:
    if table_name not in {"activities", "hobbies"}:
        raise ValueError(f"Unsupported feedback table: {table_name}")
    if feedback not in FEEDBACK_EDIT_LABEL_BY_VALUE:
        raise ValueError(f"Unsupported feedback value: {feedback}")
    if mood_after not in MOOD_LABEL_BY_VALUE:
        raise ValueError(f"Unsupported mood value: {mood_after}")

    execute_query(
        f"UPDATE {table_name} "
        "SET feedback = :feedback, mood_after = :mood_after WHERE id = :id",
        {
            "id": entry_id,
            "feedback": feedback,
            "mood_after": mood_after,
        },
    )


def render_feedback_editor(
    entries: pd.DataFrame,
    table_name: Literal["activities", "hobbies"],
    entry_name_column: str,
    key_prefix: str,
) -> None:
    if entries.empty:
        return

    entry_labels = {}
    current_feedback = {}
    current_mood = {}
    for record in entries.to_dict("records"):
        entry_id = int(record["id"])
        entry_date = date.fromisoformat(str(record["date"])[:10])
        entry_labels[entry_id] = (
            f"{entry_date:%d.%m.%Y} · {record[entry_name_column]} "
            f"(Nr. {entry_id})"
        )
        current_feedback[entry_id] = record["feedback"]
        current_mood[entry_id] = record["mood_after"]

    st.subheader("Feedback bei bestehendem Eintrag ändern")
    selected_entry_id = st.selectbox(
        "Eintrag auswählen",
        options=list(entry_labels),
        format_func=entry_labels.__getitem__,
        key=f"{key_prefix}_feedback_entry",
    )
    selected_feedback = current_feedback[selected_entry_id]
    if (
        not isinstance(selected_feedback, str)
        or selected_feedback not in FEEDBACK_EDIT_LABEL_BY_VALUE
    ):
        selected_feedback = "none"
    selected_mood = current_mood[selected_entry_id]
    if (
        not isinstance(selected_mood, str)
        or selected_mood not in MOOD_LABEL_BY_VALUE
    ):
        selected_mood = "none"

    with st.form(f"{key_prefix}_feedback_form_{selected_entry_id}"):
        feedback_choice = st.segmented_control(
            "Feedback",
            options=list(FEEDBACK_EDIT_LABEL_BY_VALUE),
            format_func=FEEDBACK_EDIT_LABEL_BY_VALUE.__getitem__,
            default=selected_feedback,
            required=True,
            key=f"{key_prefix}_feedback_value_{selected_entry_id}",
            width="stretch",
            wrap=True,
        )
        mood_after_choice = st.segmented_control(
            "Stimmung danach",
            options=list(MOOD_LABEL_BY_VALUE),
            format_func=MOOD_LABEL_BY_VALUE.__getitem__,
            default=selected_mood,
            required=True,
            key=f"{key_prefix}_mood_after_{selected_entry_id}",
            width="stretch",
            wrap=True,
        )
        submitted = st.form_submit_button(
            "Feedback speichern",
            type="primary",
            icon=":material/save:",
            width="stretch",
        )

    if submitted:
        if (
            not isinstance(feedback_choice, str)
            or feedback_choice not in FEEDBACK_EDIT_LABEL_BY_VALUE
            or not isinstance(mood_after_choice, str)
            or mood_after_choice not in MOOD_LABEL_BY_VALUE
        ):
            st.error("Bitte wähle Feedback und Stimmung danach aus.")
            return
        update_feedback(
            table_name,
            selected_entry_id,
            feedback_choice,
            mood_after_choice,
        )
        st.rerun()
