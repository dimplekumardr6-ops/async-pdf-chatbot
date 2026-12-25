from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.user import User
from app.models.password_reset_token import PasswordResetToken
from app.core.security import hash_password

from sqlalchemy import select, update
from app.models.refresh_token import RefreshToken

from app.core.security import (
    create_password_reset_token,
    hash_refresh_token
)


async def create_password_reset(
    email: str,
    db: AsyncSession
):
    try:
        # 1. Find user by email
        result = await db.execute(
            select(User).where(User.email == email)
        )

        user = result.scalar_one_or_none()

        if user is None:
            return None

        # 2. Generate reset token
        reset_token = create_password_reset_token()

        # 3. Hash the reset token
        token_hash = hash_refresh_token(reset_token)

        # 4. Calculate expiry time (5 minutes)
        expires_at = (
            datetime.now(timezone.utc).replace(tzinfo=None)
            + timedelta(
                minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
            )
        )

        # 5. Create database record
        reset_record = PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at
        )

        # 6. Save in MySQL
        db.add(reset_record)
        await db.commit()

        # Return original token for email delivery
        return user, reset_token

    except Exception as e:
        await db.rollback()
        raise Exception(
            f"Failed to create password reset token: {str(e)}"
        ) from e



async def reset_user_password(
    token: str,
    new_password: str,
    db: AsyncSession
):
    try:
        # 1. Hash the token received from the user
        token_hash = hash_refresh_token(token)

        # 2. Find the reset token in MySQL
        result = await db.execute(
            select(PasswordResetToken)
            .where(PasswordResetToken.token_hash == token_hash)
            .with_for_update()
        )

        stored_token = result.scalar_one_or_none()

        # 3. Check whether the token exists
        if stored_token is None:
            return False

        # 4. Check whether the token was already used
        if stored_token.used_at is not None:
            return False

        # 5. Check whether the token has expired
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        if stored_token.expires_at <= now:
            return False

        # 6. Find the user
        result = await db.execute(
            select(User).where(
                User.id == stored_token.user_id
            )
        )

        user = result.scalar_one_or_none()

        if user is None or not user.is_active:
            return False

        # 7. Hash the new password
        user.hashed_password = hash_password(new_password)

        # 8. Mark the reset token as used
        stored_token.used_at = now

        # Revoke all active refresh tokens for this user
        await db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.user_id == user.id,
                RefreshToken.revoked_at.is_(None)
            )
            .values(revoked_at=now)
        )
        # 9. Save changes
        await db.commit()

        return True

    except Exception as e:
        await db.rollback()
        raise Exception(
            f"Failed to reset password: {str(e)}"
        ) from e
