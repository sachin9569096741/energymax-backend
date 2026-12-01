
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.modules.blog.models.blog import Blog
from app.modules.blog.models.blog_image import BlogImage


class BlogRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_public_id(self, public_id: str):
        statement = (
            select(Blog)
            .options(selectinload(Blog.images))
            .where(Blog.public_id == public_id)
        )
        return self.db.scalar(statement)

    def get_by_slug(self, slug: str):
        return self.db.scalar(
            select(Blog).where(Blog.slug == slug)
        )

    def list(
        self,
        *,
        status: str | None = None,
        is_active: bool | None = None,
        is_featured: bool | None = None,
        category: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ):
        statement = select(Blog).options(selectinload(Blog.images))
        count_statement = select(func.count()).select_from(Blog)

        filters = []
        if status is not None:
            filters.append(Blog.status == status)
        if is_active is not None:
            filters.append(Blog.is_active == is_active)
        if is_featured is not None:
            filters.append(Blog.is_featured == is_featured)
        if category is not None:
            filters.append(Blog.category == category)

        if filters:
            statement = statement.where(*filters)
            count_statement = count_statement.where(*filters)

        statement = (
            statement.order_by(Blog.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        items = list(self.db.scalars(statement).unique().all())
        total = self.db.scalar(count_statement) or 0
        return items, total

    def create(self, blog: Blog):
        self.db.add(blog)
        self.db.flush()
        self.db.refresh(blog)
        return blog

    def update(self, blog: Blog, data: dict):
        for field, value in data.items():
            setattr(blog, field, value)
        self.db.flush()
        self.db.refresh(blog)
        return blog

    def soft_delete(self, blog: Blog):
        blog.is_active = False
        self.db.flush()
        self.db.refresh(blog)
        return blog

    def create_image(self, image: BlogImage):
        self.db.add(image)
        self.db.flush()
        self.db.refresh(image)
        return image

    def get_image(self, public_id: str):
        return self.db.scalar(
            select(BlogImage).where(BlogImage.public_id == public_id)
        )

    def delete_image(self, image: BlogImage):
        self.db.delete(image)
        self.db.flush()
