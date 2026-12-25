from typing import Any

from api.client import APIClient


def register_user(
    client: APIClient,
    username: str,
    email: str,
    password: str,
) -> dict[str, Any]:
    return client.json(
        "POST",
        "/auth/register",
        json={"username": username, "email": email, "password": password},
        timeout=30,
    )


def login_user(
    client: APIClient,
    email: str,
    password: str,
) -> dict[str, Any]:
    return client.json(
        "POST",
        "/auth/login",
        data={"username": email, "password": password},
        timeout=30,
    )


def logout_user(client: APIClient, refresh_token: str) -> dict[str, Any]:
    return client.json(
        "POST",
        "/auth/logout",
        json={"refresh_token": refresh_token},
        timeout=30,
    )


def request_password_reset(client: APIClient, email: str) -> dict[str, Any]:
    return client.json(
        "POST",
        "/auth/forgot-password",
        json={"email": email},
        timeout=30,
    )


def reset_password(
    client: APIClient,
    token: str,
    new_password: str,
) -> dict[str, Any]:
    return client.json(
        "POST",
        "/auth/reset-password",
        json={"token": token, "new_password": new_password},
        timeout=30,
    )


def get_profile(client: APIClient) -> dict[str, Any]:
    return client.json("GET", "/protected/profile", authenticated=True, timeout=30)
