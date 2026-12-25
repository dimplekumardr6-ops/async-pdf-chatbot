from fastapi import APIRouter,Depends
from app.dependencies import get_current_user
from app.models.user import User

router=APIRouter(
    prefix="/protected",
    tags=["protected"]
)

@router.get("/profile")
async def get_profile(
    current_user:User=Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email
    }