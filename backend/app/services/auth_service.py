from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.core.security import hash_password,verify_password
from app.schemas.user import UserCreate,UserLogin
from fastapi import HTTPException,status


async def register_user(
    user_data: UserCreate,
    db: AsyncSession
):
    try:
        # 1. Check duplicate email
        result = await db.execute(
            select(User).where(User.email == user_data.email)
        )

        existing_user = result.scalar_one_or_none()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )

        # 2. Hash password
        hashed_password = hash_password(user_data.password)

        # 3. Create user
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_password
        )

        # 4. Save user
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        return new_user

    except IntegrityError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="email already registered"
        )from e

    except Exception:
        await db.rollback()
        raise


###LOGIN


async def authenticate_user(
    login_data: UserLogin,
    db: AsyncSession
):
    # 1. Find user by email
    result = await db.execute(
        select(User).where(User.email == login_data.email)
    )

    user = result.scalar_one_or_none()

    # 2. Check whether user exists
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # 3. Verify password
    if not verify_password(
        login_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # 4. Check account status
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )

    # 5. Return authenticated user
    return user
