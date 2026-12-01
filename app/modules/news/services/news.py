
from datetime import datetime, timezone

from sqlalchemy.orm import Session
from fastapi import UploadFile

from app.core.media_upload import MediaUploadService
from app.modules.news.models.news import News
from app.modules.news.models.news_image import NewsImage
from app.modules.news.repositories.news import NewsRepository


class NewsService:

    ALLOWED_STATUSES = {"draft", "published", "archived"}

    def __init__(self, db: Session):
        self.repository = NewsRepository(db)
        self.media = MediaUploadService()

    def create_news(self, *, data: dict) -> News:
        if data.get("status", "draft") not in self.ALLOWED_STATUSES:
            raise ValueError("Invalid news status.")

        if self.repository.get_by_slug(data["slug"]):
            raise ValueError("News slug already exists.")

        status = data.get("status", "draft")

        news = News(**data)

        if status == "published":
            news.published_at = datetime.now(timezone.utc)

        return self.repository.create(news)

    def get_news(self, public_id: str) -> News:
        news = self.repository.get_by_public_id(public_id)
        if not news:
            raise ValueError("News not found.")
        return news

    def list_news(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
        is_active: bool | None = None,
        is_featured: bool | None = None,
    ):
        self._validate_pagination(page, page_size)

        return self.repository.list(
            status=status,
            is_active=is_active,
            is_featured=is_featured,
            offset=(page - 1) * page_size,
            limit=page_size,
        )

    def update_news(self, *, public_id: str, data: dict) -> News:
        news = self.get_news(public_id)

        if data.get("status") is not None:
            if data["status"] not in self.ALLOWED_STATUSES:
                raise ValueError("Invalid news status.")

        if "slug" in data and data["slug"] != news.slug:
            existing = self.repository.get_by_slug(data["slug"])
            if existing:
                raise ValueError("News slug already exists.")

        if data.get("status") == "published" and news.published_at is None:
            data["published_at"] = datetime.now(timezone.utc)

        return self.repository.update(news, data)

    def delete_news(self, public_id: str) -> News:
        news = self.get_news(public_id)
        return self.repository.soft_delete(news)

    async def upload_image(
        self,
        *,
        public_id: str,
        file: UploadFile,
        alt_text: str | None = None,
        display_order: int = 0,
        is_cover: bool = False,
    ) -> NewsImage:
        news = self.get_news(public_id)

        result = await self.media.upload_image(
            file,
            folder=f"energymax/news/{news.public_id}",
        )

        image = NewsImage(
            news_id=news.id,
            image_url=result["image_url"],
            cloudinary_public_id=result["cloudinary_public_id"],
            alt_text=alt_text,
            display_order=display_order,
            is_cover=is_cover,
        )

        try:
            return self.repository.create_image(image)
        except Exception:
            self.media.delete_image(result["cloudinary_public_id"])
            raise

    def delete_image(self, image_public_id: str) -> None:
        image = self.repository.get_image(image_public_id)
        if not image:
            raise ValueError("News image not found.")

        self.media.delete_image(image.cloudinary_public_id)
        self.repository.delete_image(image)

    @staticmethod
    def _validate_pagination(page: int, page_size: int):
        if page < 1:
            raise ValueError("Page must be greater than zero.")
        if not 1 <= page_size <= 100:
            raise ValueError("Page size must be between 1 and 100.")
