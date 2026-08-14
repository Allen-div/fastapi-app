from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status, Body
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.security import create_access_token
from app.schemas.auth import LoginRequest
from app.schemas.user import UserCreate, UserBase
from app.services.user import UserService

router = APIRouter()

@router.post("/register", response_model=UserBase)
async def register(user_data:UserCreate, db: AsyncSession = Depends(get_db)):
    """用户注册"""
    service = UserService(db)
    try:
        user = await service.create_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/login", response_model=None)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    """用户登录（JSON 格式）"""
    username = form_data.username
    password = form_data.password  # 修正拼写

    service = UserService(db)
    user = await service.authenticate_user(username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token = create_access_token(
        data={"sub": user.username, "user_id": user.id, "is_active": user.is_active, "full_name": user.full_name},
        expires_delta=access_token_expires
    )
    return {"access_token": token, "token_type": "bearer"}

