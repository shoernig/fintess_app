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
    page_title="Fitness Tracker",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.sidebar.title(
    "Fitness Tracker",
    icon=":material/monitor_heart:",
)
st.sidebar.caption("Dein persönlicher Gesundheitsüberblick")

require_authorized_access()

init_database()

page = st.navigation(
    [
        st.Page(
            dashboard_page,
            title="Dashboard",
            icon=":material/dashboard:",
            help="Dein Überblick über Ernährung, Bewegung und Zyklus.",
        ),
        st.Page(
            nutrition_page,
            title="Ernährung",
            icon=":material/restaurant:",
            help="Lebensmittel erfassen und Tageswerte im Blick behalten.",
        ),
        st.Page(
            activity_page,
            title="Sport",
            icon=":material/fitness_center:",
            help="Training dokumentieren und Feedback festhalten.",
        ),
        st.Page(
            hobbys,
            title="Hobbys",
            icon=":material/palette:",
            help="Kreative Aktivitäten und persönliche Interessen erfassen.",
        ),
        st.Page(
            female_stuff,
            title="Zyklus",
            icon=":material/calendar_month:",
            help="Zykluslänge, Perioden und Kalender verwalten.",
        ),
        st.Page(
            data_import_page,
            title="Datenimport",
            icon=":material/upload_file:",
            help="Vorhandene Fitness-Datenbank einmalig importieren.",
        ),
    ],
    position="top",
)
page.run()