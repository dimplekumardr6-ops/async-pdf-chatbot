
import streamlit as st

from api.auth_api import reset_password
from api.client import APIClient, APIError


def render_password_reset(client: APIClient, token: str) -> None:

    st.title("Reset your password")
    st.caption("Enter your new password below.")

    with st.form("password_reset_form"):

        new_password = st.text_input(
            "New password",
            type="password",
        )

        confirm_password = st.text_input(
            "Confirm password",
            type="password",
        )

        submitted = st.form_submit_button(
            "Reset password",
            type="primary",
            use_container_width=True,
        )

        if submitted:

            if not new_password or not confirm_password:
                st.error("Please fill in both password fields.")

            elif new_password != confirm_password:
                st.error("Passwords do not match.")

            elif len(new_password) < 8:
                st.error("Password must contain at least 8 characters.")

            else:
                try:
                    result = reset_password(
                        client,
                        token,
                        new_password,
                    )

                    st.success(
                        result.get(
                            "message",
                            "Password reset successfully."
                        )
                    )

                    st.info("You can now return to the login page.")

                except APIError as exc:
                    st.error(
                        f"Password reset failed: {exc.message}"
                    )

def render_password_reset(client: APIClient, token: str) -> None:

    st.title("Reset your password")
    st.caption("Enter your new password below.")

    with st.form("password_reset_form"):

        new_password = st.text_input(
            "New password",
            type="password",
        )

        confirm_password = st.text_input(
            "Confirm password",
            type="password",
        )

        submitted = st.form_submit_button(
            "Reset password",
            type="primary",
            use_container_width=True,
        )

        if submitted:

            if not new_password or not confirm_password:
                st.error("Please fill in both password fields.")

            elif new_password != confirm_password:
                st.error("Passwords do not match.")

            elif len(new_password) < 8:
                st.error("Password must contain at least 8 characters.")

            else:
                try:
                    result = reset_password(
                        client,
                        token,
                        new_password,
                    )

                    st.session_state.page = "Login"
                    st.query_params.clear()

                    st.success(
                        result.get(
                            "message",
                            "Password reset successfully."
                        )
                    )

                    st.rerun()

                except APIError as exc:
                    st.error(
                        f"Password reset failed: {exc.message}"
                    )

    # Back to Login button
    if st.button(
        "← Back to Login",
        use_container_width=True,
    ):
        st.session_state.page = "Login"
        st.query_params.clear()
        st.rerun()
