import streamlit as st

from src.authentication import require_authorized_access
from src.database import init_database
from src.dashboard import dashboard_page
from src.nutrition import nutrition_page
from src.activity import activity_page
from src.female_numbers import female_stuff
from src.other_hobbys import hobbys
from src.data_import import data_import_page


st.set_page_config(
    page_title="My Fitness Tracker",
    page_icon="💪",
    layout="wide"
)

require_authorized_access()

init_database()


# Sidebar
st.sidebar.title("💪 My Fitness Tracker")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Ernährung",
        "Sport", 
        "Hobbys (Musik, Kunst, etc.)",
        "Perioden- und Zyklus-Tracking 🩸🌸",
        "Datenimport",
    ],
    label_visibility="collapsed",
)


# Seiten laden
if page == "Dashboard":

    dashboard_page()

elif page == "Ernährung":

    nutrition_page()

elif page == "Sport":

    activity_page()

elif page == "Perioden- und Zyklus-Tracking 🩸🌸":

    female_stuff()

elif page == "Hobbys (Musik, Kunst, etc.)":

    hobbys()

elif page == "Datenimport":

    data_import_page()