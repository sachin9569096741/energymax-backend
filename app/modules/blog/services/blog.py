
from datetime import datetime, timezone

from sqlalchemy.orm import Session
from fastapi import UploadFile

from app.core.media_upload import MediaUploadService
from app.modules.blog.models.blog import Blog
from app.modules.blog.models.blog_image import BlogImage
from app.modules.blog.repositories.blog import BlogRepository


class BlogService:

    ALLOWED_STATUSES = {"draft", "published", "archived"}

    def __init__(self, db: Session):
        self.repository = BlogRepository(db)
        self.media = MediaUploadService()

    def create_blog(self, *, data: dict) -> Blog:
        if data.get("status", "draft") not in self.ALLOWED_STATUSES:
            raise ValueError("Invalid blog status.")

        if self.repository.get_by_slug(data["slug"]):
            raise ValueError("Blog slug already exists.")

        content = data.get("content", "")
        data["reading_time_minutes"] = max(
            1, len(content.split()) // 200
        )

        blog = Blog(**data)

        if blog.status == "published":
            blog.published_at = datetime.now(timezone.utc)

        return self.repository.create(blog)

    def get_blog(self, public_id: str) -> Blog:
        blog = self.repository.get_by_public_id(public_id)
        if not blog:
            raise ValueError("Blog not found.")
        return blog

    def list_blogs(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
        is_active: bool | None = None,
        is_featured: bool | None = None,
        category: str | None = None,
    ):
        self._validate_pagination(page, page_size)

        return self.repository.list(
            status=status,
            is_active=is_active,
            is_featured=is_featured,
            category=category,
            offset=(page - 1) * page_size,
            limit=page_size,
        )

    def update_blog(self, *, public_id: str, data: dict) -> Blog:
        blog = self.get_blog(public_id)

        if data.get("status") is not None:
            if data["status"] not in self.ALLOWED_STATUSES:
                raise ValueError("Invalid blog status.")

        if "slug" in data and data["slug"] != blog.slug:
            if self.repository.get_by_slug(data["slug"]):
                raise ValueError("Blog slug already exists.")

        if "content" in data:
            data["reading_time_minutes"] = max(
                1, len(data["content"].split()) // 200
            )

        if data.get("status") == "published" and blog.published_at is None:
            data["published_at"] = datetime.now(timezone.utc)

        return self.repository.update(blog, data)

    def delete_blog(self, public_id: str) -> Blog:
        blog = self.get_blog(public_id)
        return self.repository.soft_delete(blog)

    async def upload_image(
        self,
        *,
        public_id: str,
        file: UploadFile,
        alt_text: str | None = None,
        display_order: int = 0,
        is_cover: bool = False,
    ) -> BlogImage:
        blog = self.get_blog(public_id)

        result = await self.media.upload_image(
            file,
            folder=f"energymax/blogs/{blog.public_id}",
        )

        image = BlogImage(
            blog_id=blog.id,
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
            raise ValueError("Blog image not found.")

        self.media.delete_image(image.cloudinary_public_id)
        self.repository.delete_image(image)

    @staticmethod
    def _validate_pagination(page: int, page_size: int):
        if page < 1:
            raise ValueError("Page must be greater than zero.")
        if not 1 <= page_size <= 100:
            raise ValueError("Page size must be between 1 and 100.")
