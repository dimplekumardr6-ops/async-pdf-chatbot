import jwt
from app.core.security import create_access_token,verify_access_token
from app.config import settings


def test_create_access_token():

    token = create_access_token("101")

    decoded = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )

    assert decoded["sub"] == "101"
    assert "exp" in decoded


def test_verify_valid_token():
    token = create_access_token("101")

    payload = verify_access_token(token)

    assert payload is not None
    assert payload["sub"] == "101"


def test_verify_invalid_token():
    payload = verify_access_token("invalid-token")

    assert payload is None