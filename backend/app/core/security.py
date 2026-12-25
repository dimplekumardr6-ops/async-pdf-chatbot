from pwdlib import PasswordHash

import jwt
from datetime import datetime, timedelta, timezone
from app.config import settings

#refresh tokens

import secrets
import hashlib


# Create password hashing instance
password_hash = PasswordHash.recommended()

# Hash password during registration
def hash_password(password: str):
    return password_hash.hash(password)

# Verify password during login
def verify_password(plain_password: str,hashed_password: str):
    return password_hash.verify(
        plain_password,
        hashed_password
    )

def create_access_token(subject:str):
    expire=datetime.now(timezone.utc)+timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload={
        "sub":subject,
        "exp":expire
    }

    token=jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    return token

def verify_access_token(token: str) -> dict:

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        return payload

    except jwt.InvalidTokenError:
        return None




def create_refresh_token() -> str:
    """
    Generate a secure random refresh token.
    """
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    """
    Convert the refresh token into a SHA-256 hash.
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def create_password_reset_token() -> str:
    """
    Generate a secure password-reset token.
    """
    return secrets.token_urlsafe(48)