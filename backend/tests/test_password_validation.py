
import pytest
from pydantic import ValidationError

from app.schemas.user import UserCreate, ResetPasswordRequest


# =====================================================
# VALID PASSWORD TESTS
# =====================================================

def test_valid_registration_password():

    user = UserCreate(
        username="Dimple",
        email="dimple_test@example.com",
        password="Strong@123"
    )

    assert user.password == "Strong@123"


def test_valid_reset_password():

    request = ResetPasswordRequest(
        token="valid_reset_token",
        new_password="Strong@123"
    )

    assert request.new_password == "Strong@123"


# =====================================================
# INVALID PASSWORD TEST DATA
# =====================================================

invalid_passwords = [
    ("Aa1@abc", "Less than 8 characters"),
    ("Aa1@abcdefghijkL", "More than 15 characters"),
    ("ABCDEF1@", "Missing lowercase letter"),
    ("abcdef1@", "Missing uppercase letter"),
    ("Abcdefg@", "Missing number"),
    ("Abcdefg1", "Missing special character"),
    ("Abcdef1#", "Unsupported special character")
]


# =====================================================
# REGISTRATION PASSWORD VALIDATION
# =====================================================

@pytest.mark.parametrize(
    "password, reason",
    invalid_passwords
)
def test_invalid_registration_password(password, reason):

    with pytest.raises(ValidationError):
        UserCreate(
            username="Dimple",
            email="dimple_test@example.com",
            password=password
        )


# =====================================================
# RESET PASSWORD VALIDATION
# =====================================================

@pytest.mark.parametrize(
    "password, reason",
    invalid_passwords
)
def test_invalid_reset_password(password, reason):

    with pytest.raises(ValidationError):
        ResetPasswordRequest(
            token="valid_reset_token",
            new_password=password
        )


# =====================================================
# PASSWORD LENGTH BOUNDARY TESTS
# =====================================================

def test_password_with_exactly_8_characters():

    user = UserCreate(
        username="Dimple",
        email="dimple_test@example.com",
        password="Abcde1@X"
    )

    assert len(user.password) == 8


def test_password_with_exactly_15_characters():

    user = UserCreate(
        username="Dimple",
        email="dimple_test@example.com",
        password="Abcdefghijk1@XY"
    )

    assert len(user.password) == 15
