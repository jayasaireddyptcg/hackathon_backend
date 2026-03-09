from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.auth_schema import LoginRequest
from app.services.auth_service import AuthService
from app.api.deps import get_db, get_current_user
from app.schemas.auth_schema import RegisterRequest


router = APIRouter(prefix="/auth", tags=["auth"])

auth_service = AuthService()


@router.post("/login")
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db)
):

    result = await auth_service.login(
        db,
        payload.email,
        payload.password
    )

    if not result:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    return result





@router.post("/register")
async def register(
    payload: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):

    user = await auth_service.register(
        db,
        payload.email,
        payload.password,
        payload.first_name,
        payload.last_name,
        payload.role
    )

    if not user:
        raise HTTPException(
            status_code=400,
            detail="User already exists"
        )

    return {
        "message": "User registered successfully",
        "user_id": user.id
    }


@router.get("/me")
async def get_current_user_info(
    current_user=Depends(get_current_user)
):
    return current_user