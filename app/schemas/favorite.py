from typing import Optional

from pydantic import BaseModel
from datetime import datetime
from app.schemas.article import ArticleResponse


class FavoriteBase(BaseModel):
    article_id: int


class FavoriteCreate(FavoriteBase):
    pass


class FavoriteResponse(BaseModel):
    id: int
    user_id: int
    article_id: int
    created_at: datetime
    article: Optional[ArticleResponse] = None

    class Config:
        from_attributes = True