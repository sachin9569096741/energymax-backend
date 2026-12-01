
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.modules.news.models.news import News
from app.modules.news.models.news_image import NewsImage


class NewsRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_public_id(self, public_id: str):
        statement = (
            select(News)
            .options(selectinload(News.images))
            .where(News.public_id == public_id)
        )
        return self.db.scalar(statement)

    def get_by_slug(self, slug: str):
        return self.db.scalar(
            select(News).where(News.slug == slug)
        )

    def list(
        self,
        *,
        status: str | None = None,
        is_active: bool | None = None,
        is_featured: bool | None = None,
        offset: int = 0,
        limit: int = 20,
    ):
        statement = select(News).options(selectinload(News.images))
        count_statement = select(func.count()).select_from(News)

        filters = []
        if status is not None:
            filters.append(News.status == status)
        if is_active is not None:
            filters.append(News.is_active == is_active)
        if is_featured is not None:
            filters.append(News.is_featured == is_featured)

        if filters:
            statement = statement.where(*filters)
            count_statement = count_statement.where(*filters)

        statement = (
            statement.order_by(News.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        items = list(self.db.scalars(statement).unique().all())
        total = self.db.scalar(count_statement) or 0
        return items, total

    def create(self, news: News):
        self.db.add(news)
        self.db.flush()
        self.db.refresh(news)
        return news

    def update(self, news: News, data: dict):
        for field, value in data.items():
            setattr(news, field, value)
        self.db.flush()
        self.db.refresh(news)
        return news

    def soft_delete(self, news: News):
        news.is_active = False
        self.db.flush()
        self.db.refresh(news)
        return news

    def create_image(self, image: NewsImage):
        self.db.add(image)
        self.db.flush()
        self.db.refresh(image)
        return image

    def get_image(self, public_id: str):
        return self.db.scalar(
            select(NewsImage).where(NewsImage.public_id == public_id)
        )

    def delete_image(self, image: NewsImage):
        self.db.delete(image)
        self.db.flush()
