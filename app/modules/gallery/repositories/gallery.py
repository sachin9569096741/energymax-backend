
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.modules.gallery.models.gallery_album import GalleryAlbum
from app.modules.gallery.models.gallery_image import GalleryImage


class GalleryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_album(self, public_id: str):
        statement = (
            select(GalleryAlbum)
            .options(selectinload(GalleryAlbum.images))
            .where(GalleryAlbum.public_id == public_id)
        )
        return self.db.scalar(statement)

    def get_album_by_slug(self, slug: str):
        return self.db.scalar(
            select(GalleryAlbum).where(GalleryAlbum.slug == slug)
        )

    def list_albums(
        self,
        *,
        is_published: bool | None = None,
        is_active: bool | None = None,
        offset: int = 0,
        limit: int = 20,
    ):
        statement = select(GalleryAlbum).options(
            selectinload(GalleryAlbum.images)
        )
        count_statement = select(func.count()).select_from(GalleryAlbum)

        filters = []
        if is_published is not None:
            filters.append(GalleryAlbum.is_published == is_published)
        if is_active is not None:
            filters.append(GalleryAlbum.is_active == is_active)

        if filters:
            statement = statement.where(*filters)
            count_statement = count_statement.where(*filters)

        statement = (
            statement.order_by(GalleryAlbum.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        items = list(self.db.scalars(statement).unique().all())
        total = self.db.scalar(count_statement) or 0
        return items, total

    def create_album(self, album: GalleryAlbum):
        self.db.add(album)
        self.db.flush()
        self.db.refresh(album)
        return album

    def update_album(self, album: GalleryAlbum, data: dict):
        for field, value in data.items():
            setattr(album, field, value)
        self.db.flush()
        self.db.refresh(album)
        return album

    def get_image(self, public_id: str):
        return self.db.scalar(
            select(GalleryImage).where(
                GalleryImage.public_id == public_id
            )
        )

    def list_images(
        self,
        album_id: int,
        *,
        active_only: bool = True,
        offset: int = 0,
        limit: int = 30,
    ):
        statement = select(GalleryImage).where(
            GalleryImage.album_id == album_id
        )
        count_statement = (
            select(func.count())
            .select_from(GalleryImage)
            .where(GalleryImage.album_id == album_id)
        )

        if active_only:
            statement = statement.where(GalleryImage.is_active.is_(True))
            count_statement = count_statement.where(
                GalleryImage.is_active.is_(True)
            )

        statement = (
            statement.order_by(
                GalleryImage.display_order,
                GalleryImage.id,
            )
            .offset(offset)
            .limit(limit)
        )

        items = list(self.db.scalars(statement).all())
        total = self.db.scalar(count_statement) or 0
        return items, total

    def create_image(self, image: GalleryImage):
        self.db.add(image)
        self.db.flush()
        self.db.refresh(image)
        return image

    def update_image(self, image: GalleryImage, data: dict):
        for field, value in data.items():
            setattr(image, field, value)
        self.db.flush()
        self.db.refresh(image)
        return image

    def delete_image(self, image: GalleryImage):
        self.db.delete(image)
        self.db.flush()

    def clear_cover(self, album_id: int):
        images = self.db.scalars(
            select(GalleryImage).where(
                GalleryImage.album_id == album_id,
                GalleryImage.is_cover.is_(True),
            )
        ).all()

        for image in images:
            image.is_cover = False

        self.db.flush()
