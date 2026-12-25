
from pathlib import Path

import streamlit as st

from api.auth_api import logout_user
from api.client import APIClient, APIError, SessionExpiredError
from api.document_api import get_my_documents

from components.chat_interface import render_chat
from components.document_upload import render_documents
from components.sidebar import render_sidebar

from config import settings

from views.dashboard import render_dashboard
from views.login import render_login
from views.profile import render_profile

from utils.session import clear_authentication, initialize_session
from views.password_reset import render_password_reset


def _load_styles() -> None:
    css_path = Path(__file__).resolve().parent / "styles" / "style.css"

    if css_path.exists():
        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


def _handle_logout(client: APIClient) -> None:
    refresh_token = st.session_state.get("refresh_token")

    logout_error = None

    try:
        if refresh_token:
            logout_user(client, refresh_token)

    except APIError as exc:
        logout_error = (
            f"Backend logout could not be confirmed: {exc.message}. "
            "The local session has been cleared."
        )

    finally:
        clear_authentication()

        if logout_error:
            st.session_state["logout_notice"] = logout_error


def main() -> None:

    st.set_page_config(
        page_title="DocuChat",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_session()
    _load_styles()

    client = APIClient(settings.API_BASE_URL, st.session_state)

    # Check whether the user opened a password-reset link
    reset_token = st.query_params.get("token")

    if reset_token:
        render_password_reset(client, reset_token)
        return

    # Normal authentication flow
    if not st.session_state.authenticated:
        render_login(client)
        return

    # Fetch documents once
    try:
        result = get_my_documents(client)

        st.session_state.documents = result.get("documents", [])

    except SessionExpiredError:
        st.session_state.auth_notice = (
            "Your session expired. Please sign in again."
        )
        st.rerun()

    except APIError as exc:
        st.error(f"Could not load your documents: {exc.message}")
        st.session_state.documents = []

    # Render sidebar
    render_sidebar(
        st.session_state.documents,
        client,
        _handle_logout,
    )

    page = st.session_state.page
    documents = st.session_state.documents

    # Render selected page
    try:

        if page == "Dashboard":
            render_dashboard(documents)

        elif page == "Chat":
            render_chat(client, documents)

        elif page == "Documents":
            render_documents(client, documents)

        elif page == "Profile":
            render_profile(client)

    except SessionExpiredError:
        st.session_state.auth_notice = (
            "Your session expired. Please sign in again."
        )
        st.rerun()

    except APIError as exc:
        st.error(exc.message)


if __name__ == "__main__":
    main()
