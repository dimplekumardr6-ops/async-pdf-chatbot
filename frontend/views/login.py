import streamlit as st

from api.auth_api import (
    get_profile,
    login_user,
    register_user,
    request_password_reset,
    reset_password,
)
from api.client import APIClient, APIError
from utils.helpers import valid_password


def _password_input(
    label: str,
    key: str,
    visible: bool,
    help_text: str | None = None,
) -> str:
    return st.text_input(
        label,
        type="default" if visible else "password",
        key=key,
        help=help_text,
    )


def _finish_login(client: APIClient, result: dict) -> None:
    st.session_state.access_token = result["access_token"]
    st.session_state.refresh_token = result["refresh_token"]
    st.session_state.authenticated = True
    try:
        st.session_state.current_user = get_profile(client)
    except APIError:
        st.session_state.current_user = None
    st.rerun()


def render_login(client: APIClient) -> None:

    with st.container(key="auth-shell"):

        st.markdown(
            """
            <div class="auth-header">
                <div class="brand-mark">📚</div>
                <h1>DocuChat</h1>
                <p>Your documents, ready to answer.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.auth_notice:
            st.info(st.session_state.auth_notice)
            st.session_state.auth_notice = None

        sign_in, create_account, forgot_password, reset = st.tabs(
            ["Sign in", "Create account", "Forgot password", "Reset password"]
        )

    with sign_in:
        show_login_password = st.checkbox(
            "Show password",
            key="login_password_visible",
        )
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = _password_input(
                "Password",
                "login_password",
                show_login_password,
            )
            submitted = st.form_submit_button(
                "Sign in",
                type="primary",
                use_container_width=True,
            )
        if submitted:
            if not email.strip() or not password:
                st.error("Enter your email and password.")
            else:
                try:
                    result = login_user(client, email.strip(), password)
                    _finish_login(client, result)
                except APIError as exc:
                    st.error(exc.message)

    with create_account:
        show_register_password = st.checkbox(
            "Show password",
            key="register_password_visible",
        )
        show_register_confirm = st.checkbox(
            "Show confirmation",
            key="register_confirm_visible",
        )
        with st.form("register_form"):
            username = st.text_input("Username", key="register_username")
            email = st.text_input("Email", key="register_email")
            password = _password_input(
                "Password",
                "register_password",
                show_register_password,
                "8–15 characters; uppercase, lowercase, digit, and one of "
                "@ $ ! % * ? &.",
            )
            confirm = _password_input(
                "Confirm password",
                "register_confirm",
                show_register_confirm,
            )
            submitted = st.form_submit_button(
                "Create account",
                type="primary",
                use_container_width=True,
            )
        if submitted:
            if not username.strip() or not email.strip():
                st.error("Enter a username and email address.")
            elif not valid_password(password):
                st.error(
                    "Password must be 8–15 characters and include uppercase, "
                    "lowercase, a number, and one of @$!%*?& only."
                )
            elif password != confirm:
                st.error("The passwords do not match.")
            else:
                try:
                    register_user(client, username.strip(), email.strip(), password)
                    st.success("Account created. You can now sign in.")
                except APIError as exc:
                    st.error(exc.message)

    with forgot_password:
        st.write("Request a password-reset link by email.")
        with st.form("forgot_password_form"):
            email = st.text_input("Account email", key="forgot_email")
            submitted = st.form_submit_button("Send reset link")
        if submitted:
            if not email.strip():
                st.error("Enter your account email.")
            else:
                try:
                    result = request_password_reset(client, email.strip())
                    st.success(result.get("message", "If the account exists, an email will be sent."))
                except APIError as exc:
                    st.error(exc.message)

    with reset:
        query_token = st.query_params.get("token", "")
        if isinstance(query_token, list):
            query_token = query_token[0] if query_token else ""
        show_reset_password = st.checkbox(
            "Show new password",
            key="reset_password_visible",
        )
        show_reset_confirm = st.checkbox(
            "Show confirmation",
            key="reset_confirm_visible",
        )
        with st.form("reset_password_form"):
            token = st.text_input(
                "Reset token",
                value=str(query_token),
                key="reset_token",
            )
            password = _password_input(
                "New password",
                "reset_password",
                show_reset_password,
            )
            confirm = _password_input(
                "Confirm new password",
                "reset_confirm",
                show_reset_confirm,
            )
            submitted = st.form_submit_button(
                "Reset password",
                type="primary",
                use_container_width=True,
            )
        if submitted:
            if not token.strip():
                st.error("The reset token is required.")
            elif not valid_password(password):
                st.error(
                    "Password must be 8–15 characters and include uppercase, "
                    "lowercase, a number, and one of @$!%*?& only."
                )
            elif password != confirm:
                st.error("The passwords do not match.")
            else:
                try:
                    result = reset_password(client, token.strip(), password)
                    st.success(result.get("message", "Password reset successfully."))
                except APIError as exc:
                    st.error(exc.message)
