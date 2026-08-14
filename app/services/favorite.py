from typing import List, Tuple

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.article import Article
from app.models.favorite import Favorite
from app.schemas.favorite import FavoriteResponse, FavoriteCreate


class FavoriteService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_favorite(self, user_id: int, article_id: int) -> FavoriteResponse:
        """获取收藏"""
        query = select(Favorite).where(Favorite.user_id == user_id, Favorite.article_id == article_id)
        result = await self.db.execute(query)
        favorite = result.scalar_one_or_none()
        return favorite

    async def add_favorite(self, user_id: int, article_id: int) -> FavoriteResponse:
        """创建收藏"""
        favorite = await self.get_favorite(user_id, article_id)
        if favorite:
            raise ValueError(f"用户: id={user_id}已收藏文章: id={article_id}")
        favorite = Favorite(
            user_id=user_id,
            article_id=article_id
        )
        self.db.add(favorite)
        try:
            await self.db.commit()
            await self.db.refresh(favorite)
            return favorite
        except Exception as e:
            await self.db.rollback()
            raise ValueError(e)

    async def get_favorite_by_id(self, favorite_id: int) -> FavoriteResponse:
        """通过ID获取收藏"""
        query = select(Favorite).where(Favorite.id == favorite_id)
        result = await self.db.execute(query)
        favorite = result.scalar_one_or_none()
        return favorite

    async def remove_favorite(self, favorite_id: int) -> None:
        """删除收藏"""
        favorite = await self.get_favorite_by_id(favorite_id)
        if not favorite:
            raise ValueError(f"收藏: id={favorite_id}不存在")
        await self.db.delete(favorite)
        await self.db.commit()

    async def get_favorites(self, user_id: int, page : int = 1, page_size: int = 10) -> Tuple[List[Favorite], int]:
        """
        获取收藏列表
        :param page:
        :param page_size:
        :param user_id:
        :return:
        """
        query = select(Favorite).options(selectinload(Favorite.article).selectinload(Article.author))
        count_query = select(func.count()).select_from(Favorite)

        query = query.where(Favorite.user_id == user_id)
        count_query = count_query.where(Favorite.user_id == user_id)

        # 获取总数
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()

        # 获取分页数据
        query = query.order_by(Favorite.created_at.desc()).offset((page-1)*page_size).limit(page_size)
        result = await self.db.execute(query)
        favorites = result.scalars().all()

        return favorites, total



