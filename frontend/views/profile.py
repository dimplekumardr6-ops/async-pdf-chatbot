import streamlit as st

from api.auth_api import get_profile
from api.client import APIClient, APIError, SessionExpiredError


def render_profile(client: APIClient) -> None:
    st.title("Your profile")
    try:
        profile = get_profile(client)
        st.session_state.current_user = profile
        st.markdown(f"### {profile['username']}")
        st.write(f"**Email:** {profile['email']}")
        st.write(f"**Account ID:** {profile['id']}")
    except SessionExpiredError:
        st.session_state.auth_notice = "Your session expired. Please sign in again."
        st.rerun()
    except APIError as exc:
        st.error(f"Could not load your profile: {exc.message}")
