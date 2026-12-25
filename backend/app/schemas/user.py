
from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict
)
from datetime import datetime


# =====================================================
# PASSWORD VALIDATION
# =====================================================

PASSWORD_REGEX = (
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)"
    r"(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$"
)


# =====================================================
# USER REGISTRATION SCHEMAS
# =====================================================

# Data received during registration
class UserCreate(BaseModel):
    model_config = ConfigDict(regex_engine="python-re")

    username: str
    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=15,
        pattern=PASSWORD_REGEX
    )


# Data returned to the client
class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =====================================================
# USER LOGIN SCHEMA
# =====================================================

class UserLogin(BaseModel):
    email: EmailStr
    password: str


# =====================================================
# JWT TOKEN SCHEMAS
# =====================================================

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# =====================================================
# REFRESH TOKEN SCHEMA
# =====================================================

class RefreshTokenRequest(BaseModel):
    refresh_token: str


# =====================================================
# FORGOT PASSWORD SCHEMA
# =====================================================

class ForgotPasswordRequest(BaseModel):
    email: EmailStr


# =====================================================
# RESET PASSWORD SCHEMA
# =====================================================

class ResetPasswordRequest(BaseModel):
    model_config = ConfigDict(regex_engine="python-re")

    token: str
    new_password: str = Field(
        min_length=8,
        max_length=15,
        pattern=PASSWORD_REGEX
    )
