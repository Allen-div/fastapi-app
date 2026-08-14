from typing import Optional, Tuple, List

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.article import Article
from app.schemas.article import ArticleCreate, ArticleUpdate


class ArticleService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_article(self, author_id: int, article_data: ArticleCreate) -> Article:
        """创建文章"""
        article = Article(
            title=article_data.title,
            content=article_data.content,
            summary=article_data.summary,
            author_id=author_id,
        )
        self.db.add(article)
        await self.db.commit()
        await self.db.refresh(article)
        return article

    async def get_articles(self, author_id: int = None, page: int = 1, page_size: int = 10, search: str = None) -> Tuple[List[Article], int]:
        """获取文章列表"""
        query = select(Article).options(selectinload(Article.author))  # 主查询带 selectinload，确保返回的文章列表中的 author 已预加载
        query_count = select(func.count()).select_from(Article)
        if author_id:
            query = query.where(Article.author_id == author_id)
            query_count = query_count.where(Article.author_id == author_id)

        if search:
            query = query.where(and_(Article.title.like(f"%{search}%") | Article.content.contains(f"%{search}%")))
            query_count = query_count.where(and_(Article.title.like(f"%{search}%") | Article.content.contains(f"%{search}%")))

        total_result = await self.db.execute(query_count)
        total = total_result.scalar()

        query = query.order_by(Article.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        articles = result.scalars().all()
        return articles, total

    async def get_article_by_id(self, article_id: int) -> Optional[Article]:
        """通过ID获取文章"""
        query = select(Article).options(selectinload(Article.author)).where(Article.id == article_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def increment_view_count(self, article_id: int) -> Optional[Article]:
        article = await self.get_article_by_id(article_id)
        if article:
            article.view_count += 1
            await self.db.commit()
            await self.db.refresh(article)
            return article
        else:
            raise ValueError(f"文章: id={article_id}不存在")


    async def update_article(self, article_id: int, article_data: ArticleUpdate) -> Optional[Article]:
        """更新文章"""
        article = await self.get_article_by_id(article_id)
        article.title = article_data.title or article.title
        article.content = article_data.content or article.content
        article.summary = article_data.summary or article.summary
        try:
            await self.db.commit()
            await self.db.refresh(article)
            return article
        except Exception as e:
            await self.db.rollback()
            raise ValueError(e)


    async def delete_article(self, article_id: int) -> None:
        """删除文章"""
        article = await self.get_article_by_id(article_id)
        if not article:
            raise ValueError(f"文章: id={article_id}不存在")
        await self.db.delete(article)
        await self.db.commit()


