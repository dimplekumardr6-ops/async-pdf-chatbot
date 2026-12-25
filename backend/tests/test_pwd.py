from app.core.security import hash_password, verify_password


def test_password_hashing():

    password = "password123"

    hashed = hash_password(password)

    print("Original:", password)
    print("Hashed:", hashed)

    assert verify_password("password123", hashed) is True
    assert verify_password("wrongpassword", hashed) is False