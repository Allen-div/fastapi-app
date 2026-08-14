from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.favorite import FavoriteResponse, FavoriteCreate, FavoriteBase
from app.services.article import ArticleService
from app.services.favorite import FavoriteService

router = APIRouter()


@router.post("/")
async def add_favorite(
        favorite: FavoriteCreate,
        current_user: User = Depends(get_current_active_user),
        db: AsyncSession = Depends(get_db)
):
    """添加收藏"""
    service = FavoriteService(db)
    a_service = ArticleService(db)
    article = await a_service.get_article_by_id(favorite.article_id)
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found"
        )
    favorite = await service.add_favorite(current_user.id, favorite.article_id)
    return favorite


@router.delete("/{article_id}")
async def remove_favorite(
    article_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """取消收藏"""
    service = FavoriteService(db)
    favorite = await service.get_favorite(current_user.id, article_id)
    if not favorite:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Favorite not found"
        )
    await service.remove_favorite(favorite.id)
    return {'msg': 'ok', 'id': favorite.id}


@router.get('/me')
async def get_my_favorites(
        page: int = Query(1, ge=0),
        page_size: int = Query(10, ge=1, lt=1000),
        current_user: User = Depends(get_current_active_user),
        db: AsyncSession = Depends(get_db)
):
    """获取当前用户的收藏列表"""
    service = FavoriteService(db)
    print("--------------------", current_user.id, page, page_size)
    favorites, count = await service.get_favorites(current_user.id, page, page_size)
    return {
        "favorites": favorites,
        "total": favorites
    }