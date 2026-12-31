import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


REQUIRED_AUTH_SETTINGS = (
    "redirect_uri",
    "cookie_secret",
    "client_id",
    "client_secret",
    "server_metadata_url",
)


def _normalize_allowed_emails(value: object) -> set[str] | None:
    if isinstance(value, str):
        emails = [value]
    elif isinstance(value, list):
        emails = value
    else:
        return None

    if not emails or any(
        not isinstance(email, str) or not email.strip()
        for email in emails
    ):
        return None

    return {email.strip().casefold() for email in emails}


def require_authorized_access() -> None:
    try:
        auth_settings = st.secrets["auth"]
        authorization_settings = st.secrets["authorization"]
    except (KeyError, StreamlitSecretNotFoundError):
        st.error(
            "Die Anmeldung ist noch nicht konfiguriert. "
            "Richte die benötigten Einträge in Streamlit Secrets ein.",
            title="Konfiguration erforderlich",
        )
        st.stop()

    raw_allowed_emails = authorization_settings.get("allowed_emails")
    if raw_allowed_emails is None:
        raw_allowed_emails = authorization_settings.get("allowed_email")
    allowed_emails = _normalize_allowed_emails(raw_allowed_emails)

    missing_settings = [
        setting
        for setting in REQUIRED_AUTH_SETTINGS
        if not auth_settings.get(setting)
    ]
    if missing_settings or allowed_emails is None:
        st.error(
            "Bitte vervollständige die OIDC-Einstellungen und die "
            "Liste der freigegebenen E-Mail-Adressen in Streamlit Secrets.",
            title="Konfiguration erforderlich",
        )
        st.stop()

    if not st.user.is_logged_in:
        st.title(
            "Willkommen zurück",
            icon=":material/monitor_heart:",
        )
        st.caption("Melde dich mit einem freigegebenen Google-Konto an.")
        if st.button(
            "Mit Google anmelden",
            type="primary",
            icon=":material/login:",
            width="stretch",
        ):
            st.login()
        st.stop()

    user_email = st.user.get("email")
    email_verified = st.user.get("email_verified")
    if (
        not isinstance(user_email, str)
        or email_verified is not True
        or user_email.casefold() not in allowed_emails
    ):
        st.error(
            "Dieses Google-Konto ist für den persönlichen Fitness-Tracker "
            "nicht freigegeben."
        )
        if st.button("Abmelden", icon=":material/logout:"):
            st.logout()
        st.stop()

    with st.sidebar:
        st.caption(f"Angemeldet als {user_email}")
        if st.button(
            "Abmelden",
            key="logout",
            icon=":material/logout:",
            type="tertiary",
        ):
            st.logout()
