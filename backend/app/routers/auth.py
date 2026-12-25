from fastapi import APIRouter,Depends,status,HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.user import UserCreate,UserResponse,UserLogin,TokenResponse
from app.services.auth_service import register_user,authenticate_user
from app.core.security import create_access_token,create_refresh_token

from app.services.token_services import save_refresh_token
from app.schemas.user import RefreshTokenRequest
from app.services.token_services import rotate_refresh_token,revoke_refresh_token

from fastapi import BackgroundTasks
from app.schemas.user import ForgotPasswordRequest

from app.services.password_reset_service import create_password_reset

from app.services.email_service import send_welcome_email,send_password_reset_email
from app.schemas.user import ResetPasswordRequest

from app.services.password_reset_service import reset_user_password
from fastapi.security import OAuth2PasswordRequestForm
from app.core.limiter import limiter
from fastapi import Request
from app.config import settings

auth_router=APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@auth_router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def register(
    user_data: UserCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    try:
        # 1. Register user in MySQL
        new_user = await register_user(user_data, db)

        # 2. Schedule welcome email
        background_tasks.add_task(
            send_welcome_email,
            to_email=new_user.email,
            username=new_user.username
        )

        # 3. Return registered user
        return new_user

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )

@auth_router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
async def login(
    request:Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    login_data = UserLogin(
        email=form_data.username,
        password=form_data.password
    )
    # 1. Verify email and password
    user = await authenticate_user(login_data, db)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 2. Generate access token
    access_token = create_access_token(
        subject=str(user.id)
    )

    # 3. Generate refresh token
    refresh_token = create_refresh_token()

    # 4. Save refresh-token hash in MySQL
    await save_refresh_token(
        token=refresh_token,
        user_id=user.id,
        db=db
    )

    # 5. Return both tokens
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@auth_router.post("/refresh", response_model=TokenResponse)
async def refresh_access_token(
    token_data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        # 1. Validate and rotate the refresh token
        result = await rotate_refresh_token(
            token=token_data.refresh_token,
            db=db
        )

        # 2. Check whether the refresh token is valid
        if result is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid, expired or revoked refresh token"
            )

        user, new_refresh_token = result

        # 3. Generate a new access token
        new_access_token = create_access_token(
            subject=str(user.id)
        )

        # 4. Return both new tokens
        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to refresh access token"
        ) from e


###Logout

@auth_router.post("/logout")
async def logout(
    token_data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        # Revoke the refresh token
        revoked = await revoke_refresh_token(
            token=token_data.refresh_token,
            db=db
        )

        if not revoked:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or already revoked refresh token"
            )

        return {
            "message": "Logged out successfully"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        ) from e



@auth_router.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    try:
        # 1. Find user and create reset token
        result = await create_password_reset(
            email=request.email,
            db=db
        )

        # 2. If user exists, prepare reset email
        if result is not None:
            user, reset_token = result

            # 3. Create reset link
            reset_link = (
                f"{settings.FRONTEND_URL}/?token={reset_token}"
            )

            # 4. Schedule reset email
            background_tasks.add_task(
                send_password_reset_email,
                to_email=user.email,
                username=user.username,
                reset_link=reset_link
            )

        # 5. Return generic response
        return {
            "message": (
                "If an account exists with this email, "
                "a password reset link will be sent."
            )
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to process password reset request"
        ) from e



@auth_router.post("/reset-password")
async def reset_password(
    request: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        # 1. Validate token and update password
        success = await reset_user_password(
            token=request.token,
            new_password=request.new_password,
            db=db
        )

        # 2. Check whether password reset succeeded
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid, expired or already used reset token"
            )

        # 3. Return success response
        return {
            "message": "Password reset successfully"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to reset password"
        ) from e
