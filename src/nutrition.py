import streamlit as st
from datetime import date

from src.food_database import (
    FOOD_DATABASE,
    get_food_categories,
    calculate_nutrition,
    add_food
)

from src.database import execute_query, fetch_data


def protein_suggestion_for_category(category):
    proteins = [
        values[1]
        for values in FOOD_DATABASE.get(category, {}).values()
    ]
    if not proteins:
        return 0.0
    return round(sum(proteins) / len(proteins), 1)


def update_new_food_protein_suggestion():
    category = st.session_state["new_food_category"]
    st.session_state["new_food_protein"] = (
        protein_suggestion_for_category(category)
    )

def delete_nutrition_entry(entry_ids, selected_day):
    click = st.session_state.get("nutrition_delete_action")
    if click is None:
        return

    entry_id = int(entry_ids[click.row])
    execute_query(
        "DELETE FROM nutrition WHERE id = :id AND date = :date",
        {"id": entry_id, "date": selected_day}
    )


def get_all_foods():
    """Alle Lebensmittel aus sämtlichen Kategorien sammeln."""

    foods = []

    for category, items in FOOD_DATABASE.items():
        for food, values in items.items():

            foods.append({
                "name": food,
                "category": category,
                "calories": values[0],
                "protein": values[1],
                "portion": values[2]
            })

    return foods


def nutrition_page():

    st.title("Ernährung", icon=":material/restaurant:")
    st.caption("Lebensmittel erfassen und deine Tageswerte im Blick behalten.")

    st.subheader(
        "Lebensmittel hinzufügen",
        icon=":material/add_shopping_cart:",
    )

    all_foods = get_all_foods()

    food_names = [food["name"] for food in all_foods]

    food_lookup = {
        food["name"]: food for food in all_foods
    }

    selected_date = st.date_input(
        "Datum",
        date.today(),
        key="nutrition_entry_date"
    )

    food = st.selectbox(
        "Lebensmittel suchen",
        options=food_names,
        index=None,
        placeholder="Lebensmittel eintippen …",
        key="nutrition_food_select"
    )

    if food:
        selected_food = food_lookup[food]
        st.caption(f"Kategorie: {selected_food['category']}")

        amount_key = f"nutrition_amount_{food}"
        if amount_key not in st.session_state:
            st.session_state[amount_key] = int(selected_food["portion"])

        amount = st.number_input(
            "Menge (g)",
            min_value=1,
            max_value=2000,
            key=amount_key
        )

        calories, protein = calculate_nutrition(food, amount)
        st.info(
            f"Geschätzt: **{protein} g Protein** | "
            f"{calories} kcal"
        )

        if st.button(
            "Lebensmittel hinzufügen",
            key="nutrition_add_entry",
            type="primary",
            icon=":material/add:",
            width="stretch",
        ):
            execute_query("""
                INSERT INTO nutrition
                (date, meal, food, quantity, calories,
                protein, carbs, fat)
                VALUES (:date, :meal, :food, :quantity, :calories,
                        :protein, :carbs, :fat)
            """, {
                "date": selected_date,
                "meal": None,
                "food": food,
                "quantity": amount,
                "calories": calories,
                "protein": protein,
                "carbs": 0,
                "fat": 0,
            })
            st.success(
                f"{food} hinzugefügt! "
                f"Protein: {protein} g"
            )

    st.divider()

    st.subheader("Deine Ernährung", icon=":material/restaurant_menu:")

    selected_day = st.date_input(
        "Datum anzeigen",
        date.today(),
        key="nutrition_view"
    )

    df = fetch_data(
        "SELECT * FROM nutrition WHERE date = :date ORDER BY id",
        {"date": selected_day}
    )

    if not df.empty:

        table_df = df[[
            "id",
            "meal",
            "food",
            "quantity",
            "calories",
            "protein"
        ]].copy()
        table_df["delete"] = ":material/delete:"

        edited_df = st.data_editor(
            table_df,
            key=f"nutrition_entries_{selected_day}",
            hide_index=True,
            disabled=["id", "meal", "food", "calories", "protein"],
            column_config={
                "id": None,
                "meal": st.column_config.TextColumn("Mahlzeit"),
                "food": st.column_config.TextColumn("Lebensmittel"),
                "quantity": st.column_config.NumberColumn(
                    "Menge (g)",
                    min_value=1,
                    max_value=2000,
                    step=1,
                    format="%d"
                ),
                "calories": st.column_config.NumberColumn(
                    "Kalorien (kcal)",
                    format="%d"
                ),
                "protein": st.column_config.NumberColumn(
                    "Protein (g)",
                    format="%.1f"
                ),
                "delete": st.column_config.ButtonColumn(
                    "Löschen",
                    help="Eintrag löschen",
                    type="tertiary",
                    on_click=delete_nutrition_entry,
                    args=(tuple(df["id"].astype(int)), selected_day),
                    key="nutrition_delete_action"
                )
            },
            alt="Ernährungseinträge des ausgewählten Tages"
        )

        original_entries = df.set_index("id")
        updates = []
        for _, entry in edited_df.iterrows():
            entry_id = int(entry["id"])
            original = original_entries.loc[entry_id]
            new_quantity = entry["quantity"]

            try:
                quantity = int(new_quantity)
            except (TypeError, ValueError, OverflowError):
                st.error("Bitte gib für jede Menge eine ganze Zahl ein.")
                st.stop()

            if quantity != new_quantity or not 1 <= quantity <= 2000:
                st.error("Die Menge muss zwischen 1 und 2000 g liegen.")
                st.stop()

            old_quantity = float(original["quantity"])
            if quantity == old_quantity:
                continue

            if old_quantity <= 0:
                st.error(
                    "Ein Eintrag mit ungültiger bisheriger Menge "
                    "kann nicht angepasst werden."
                )
                st.stop()

            nutrition_factor = quantity / old_quantity
            updates.append((
                quantity,
                round(float(original["calories"]) * nutrition_factor),
                round(float(original["protein"]) * nutrition_factor, 1),
                entry_id
            ))

        for quantity, calories, protein, entry_id in updates:
            execute_query(
                """
                UPDATE nutrition
                SET quantity = :quantity, calories = :calories,
                    protein = :protein
                WHERE id = :id AND date = :date
                """,
                {
                    "quantity": quantity,
                    "calories": calories,
                    "protein": protein,
                    "id": entry_id,
                    "date": selected_day,
                }
            )

        if updates:
            st.rerun()

        with st.container(horizontal=True):
            st.metric(
                "Kalorien",
                f"{df['calories'].sum():.0f} kcal",
                border=True,
            )
            st.metric(
                "Protein",
                f"{df['protein'].sum():.1f} g",
                border=True,
            )

    else:

        st.info("Noch keine Lebensmittel eingetragen.")

    with st.expander(
        "Neues Lebensmittel hinzufügen",
        icon=":material/add:",
    ):

        new_category = st.selectbox(
            "Kategorie",
            get_food_categories(),
            key="new_food_category",
            on_change=update_new_food_protein_suggestion
        )

        if "new_food_protein" not in st.session_state:
            st.session_state["new_food_protein"] = (
                protein_suggestion_for_category(new_category)
            )

        st.caption(
            "Der Vorschlag ist der Durchschnitt der Lebensmittel in dieser "
            "Kategorie und lässt sich anpassen."
        )

        new_name = st.text_input("Name des Lebensmittels")

        col1, col2 = st.columns(2)

        with col1:
            new_calories = st.number_input(
                "Kalorien pro 100 g",
                min_value=0,
                value=100
            )

        with col2:
            new_protein = st.number_input(
                "Protein pro 100 g",
                min_value=0.0,
                key="new_food_protein"
            )

        new_portion = st.number_input(
            "Standardportion in Gramm",
            min_value=1,
            value=100
        )

        if st.button("Lebensmittel speichern"):

            if new_name.strip():

                add_food(
                    new_category,
                    new_name.strip(),
                    new_calories,
                    new_protein,
                    new_portion
                )

                st.success(f"{new_name} wurde hinzugefügt!")
                st.rerun()

            else:
                st.warning("Bitte einen Namen eingeben.")