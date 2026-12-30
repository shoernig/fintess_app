import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


REQUIRED_AUTH_SETTINGS = (
    "redirect_uri",
    "cookie_secret",
    "client_id",
    "client_secret",
    "server_metadata_url",
)


def require_single_user_access() -> None:
    try:
        auth_settings = st.secrets["auth"]
        allowed_email = st.secrets["authorization"]["allowed_email"].strip()
    except (KeyError, StreamlitSecretNotFoundError):
        st.error(
            "Die Anmeldung ist noch nicht konfiguriert. "
            "Richte die benötigten Einträge in Streamlit Secrets ein.",
            title="Konfiguration erforderlich",
        )
        st.stop()

    missing_settings = [
        setting
        for setting in REQUIRED_AUTH_SETTINGS
        if not auth_settings.get(setting)
    ]
    if missing_settings or not allowed_email:
        st.error(
            "Bitte vervollständige die OIDC-Einstellungen und die "
            "freigegebene E-Mail-Adresse in Streamlit Secrets.",
            title="Konfiguration erforderlich",
        )
        st.stop()

    if not st.user.is_logged_in:
        st.title("Persönlicher Fitness-Tracker")
        st.write("Melde dich mit deinem freigegebenen Google-Konto an.")
        if st.button("Mit Google anmelden", type="primary"):
            st.login()
        st.stop()

    user_email = st.user.get("email")
    email_verified = st.user.get("email_verified")
    if (
        not user_email
        or email_verified is not True
        or user_email.casefold() != allowed_email.casefold()
    ):
        st.error(
            "Dieses Google-Konto ist für den persönlichen Fitness-Tracker "
            "nicht freigegeben."
        )
        if st.button("Abmelden"):
            st.logout()
        st.stop()

    with st.sidebar:
        st.caption(f"Angemeldet als {user_email}")
        if st.button("Abmelden", key="logout"):
            st.logout()
