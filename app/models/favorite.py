from sqlalchemy import Column, Integer, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    # 关系
    user = relationship("User", backref="favorites")
    article = relationship("Article", back_populates="favorites")

    # 确保每个用户只能收藏同一篇文章一次
    __table_args__ = (
        UniqueConstraint('user_id', 'article_id', name='unique_user_article_favorite'),
    )