from fastapi import APIRouter, Depends, status, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.article import ArticleCreate, ArticleResponse, ArticleListResponse, ArticleUpdate
from app.services.article import ArticleService

router = APIRouter()


@router.post('/', response_model=ArticleResponse, status_code=status.HTTP_201_CREATED)
async def create_article(
        article_data: ArticleCreate,
        current_user: User = Depends(get_current_active_user),
        db: AsyncSession = Depends(get_db)
):
    service = ArticleService(db)
    article = await service.create_article(current_user.id, article_data)
    return article


@router.get('/', response_model=ArticleListResponse)
async def get_articles(
        page: int = Query(1, ge=0),
        page_size: int = Query(10, ge=1, lt=1000),
        author_id: Optional[int] = None,
        search: Optional[str] = None,
        db: AsyncSession = Depends(get_db)
):
    service = ArticleService(db)
    articles, total = await service.get_articles(author_id, page, page_size, search)
    return {
        "items": articles,
        "total": total
    }


@router.get('/{article_id}', response_model=ArticleResponse)
async def get_article(
        article_id: int,
        db: AsyncSession = Depends(get_db)
):
    service = ArticleService(db)
    article = await service.get_article_by_id(article_id)
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found"
        )
    # 增加浏览量（异步）
    await service.increment_view_count(article_id)
    return article


@router.put('/{article_id}', response_model=ArticleResponse)
async def update_article(
        article_id: int,
        article_data: ArticleUpdate,
        current_user: User = Depends(get_current_active_user),
        db: AsyncSession = Depends(get_db)
):
    service = ArticleService(db)
    user_id = current_user.id
    article = await service.get_article_by_id(article_id)
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found"
        )
    if article.author_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions update article"
        )
    updated_article = await service.update_article(article_id, article_data)
    return updated_article


@router.delete("/{article_id}", response_model=None)
async def delete_article(
        article_id: int,
        current_user: User = Depends(get_current_active_user),
        db: AsyncSession = Depends(get_db)
):
    service = ArticleService(db)
    article = await service.get_article_by_id(article_id)
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found"
        )
    if article.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions delete article"
        )
    await service.delete_article(article_id)
    return {'msg': 'ok', 'id': article_id}