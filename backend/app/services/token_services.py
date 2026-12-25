from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.refresh_token import RefreshToken
from app.core.security import hash_refresh_token
from sqlalchemy import select

from app.models.user import User
from app.core.security import create_refresh_token


async def save_refresh_token(
    token: str,
    user_id: int,
    db: AsyncSession
):
    # Calculate refresh-token expiry (7 days)
    expires_at = (
        datetime.now(timezone.utc).replace(tzinfo=None)
        + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )

    # Hash the original token
    token_hash = hash_refresh_token(token)

    # Create database record
    refresh_token_record = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at
    )

    # Save in MySQL
    db.add(refresh_token_record)

    await db.commit()
    await db.refresh(refresh_token_record)

    return refresh_token_record


async def rotate_refresh_token(
    token: str,
    db: AsyncSession
):
    try:
        # 1. Hash the token received from the client
        token_hash = hash_refresh_token(token)

        # 2. Find the token and lock its database row
        result = await db.execute(
            select(RefreshToken)
            .where(RefreshToken.token_hash == token_hash)
            .with_for_update()
        )

        stored_token = result.scalar_one_or_none()

        # 3. Check whether the token exists
        if stored_token is None:
            return None

        # 4. Check whether it is revoked or expired
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        if stored_token.revoked_at is not None:
            return None

        if stored_token.expires_at <= now:
            return None

        # 5. Find the user
        result = await db.execute(
            select(User).where(User.id == stored_token.user_id)
        )

        user = result.scalar_one_or_none()

        if user is None or not user.is_active:
            return None

        # 6. Generate a new refresh token
        new_token = create_refresh_token()

        # 7. Revoke the old refresh token
        stored_token.revoked_at = now

        # 8. Create a new refresh-token record
        new_expires_at = now + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        new_record = RefreshToken(
            user_id=user.id,
            token_hash=hash_refresh_token(new_token),
            expires_at=new_expires_at
        )

        db.add(new_record)

        # 9. Save changes
        await db.commit()

        return user, new_token

    except Exception as e:
        await db.rollback()
        raise Exception(
            f"Failed to rotate refresh token: {str(e)}"
        ) from e


async def revoke_refresh_token(
    token: str,
    db: AsyncSession
):
    try:
        # 1. Hash the refresh token
        token_hash = hash_refresh_token(token)

        # 2. Find the token in the database
        result = await db.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash
            )
        )

        stored_token = result.scalar_one_or_none()

        # 3. Check whether the token exists
        if stored_token is None:
            return False

        # 4. Check whether it is already revoked
        if stored_token.revoked_at is not None:
            return False

        # 5. Revoke the refresh token
        stored_token.revoked_at = (
            datetime.now(timezone.utc).replace(tzinfo=None)
        )

        # 6. Save changes
        await db.commit()

        return True

    except Exception as e:
        await db.rollback()
        raise Exception(
            f"Failed to revoke refresh token: {str(e)}"
        ) from e