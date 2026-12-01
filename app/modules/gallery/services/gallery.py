
from datetime import datetime, timezone

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.media_upload import MediaUploadService
from app.modules.gallery.models.gallery_album import GalleryAlbum
from app.modules.gallery.models.gallery_image import GalleryImage
from app.modules.gallery.repositories.gallery import GalleryRepository


class GalleryService:

    MAX_FILES_PER_REQUEST = 10

    def __init__(self, db: Session):
        self.repository = GalleryRepository(db)
        self.media = MediaUploadService()

    def create_album(self, *, data: dict) -> GalleryAlbum:
        if self.repository.get_album_by_slug(data["slug"]):
            raise ValueError("Gallery album slug already exists.")

        return self.repository.create_album(GalleryAlbum(**data))

    def get_album(self, public_id: str) -> GalleryAlbum:
        album = self.repository.get_album(public_id)
        if not album:
            raise ValueError("Gallery album not found.")
        return album

    def list_albums(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        is_published: bool | None = None,
        is_active: bool | None = None,
    ):
        self._validate_pagination(page, page_size)

        return self.repository.list_albums(
            is_published=is_published,
            is_active=is_active,
            offset=(page - 1) * page_size,
            limit=page_size,
        )

    def update_album(self, *, public_id: str, data: dict) -> GalleryAlbum:
        album = self.get_album(public_id)

        if "slug" in data and data["slug"] != album.slug:
            if self.repository.get_album_by_slug(data["slug"]):
                raise ValueError("Gallery album slug already exists.")

        if data.get("is_published") is True and album.published_at is None:
            data["published_at"] = datetime.now(timezone.utc)

        return self.repository.update_album(album, data)

    async def bulk_upload(
        self,
        *,
        album_public_id: str,
        files: list[UploadFile],
    ) -> dict:
        album = self.get_album(album_public_id)

        if not files:
            raise ValueError("At least one image is required.")

        if len(files) > self.MAX_FILES_PER_REQUEST:
            raise ValueError(
                "Maximum 10 images are allowed per upload request."
            )

        uploaded = []
        errors = []

        existing_images, total = self.repository.list_images(
            album.id,
            active_only=False,
            offset=0,
            limit=1,
        )

        next_order = total

        for file in files:
            cloudinary_public_id = None

            try:
                result = await self.media.upload_image(
                    file,
                    folder=f"energymax/gallery/{album.public_id}",
                )

                cloudinary_public_id = result["cloudinary_public_id"]

                image = GalleryImage(
                    album_id=album.id,
                    image_url=result["image_url"],
                    cloudinary_public_id=cloudinary_public_id,
                    display_order=next_order,
                )

                self.repository.create_image(image)
                uploaded.append(image)
                next_order += 1

            except Exception as exc:
                if cloudinary_public_id:
                    try:
                        self.media.delete_image(cloudinary_public_id)
                    except Exception:
                        pass

                errors.append(
                    f"{file.filename or 'Unknown file'}: {str(exc)}"
                )

        return {
            "uploaded": len(uploaded),
            "failed": len(errors),
            "items": uploaded,
            "errors": errors,
        }

    def update_image(self, public_id: str, data: dict) -> GalleryImage:
        image = self.repository.get_image(public_id)
        if not image:
            raise ValueError("Gallery image not found.")

        return self.repository.update_image(image, data)

    def set_cover(self, public_id: str) -> GalleryImage:
        image = self.repository.get_image(public_id)

        if not image or not image.is_active:
            raise ValueError("Active gallery image not found.")

        self.repository.clear_cover(image.album_id)

        return self.repository.update_image(
            image,
            {"is_cover": True},
        )

    def delete_image(self, public_id: str) -> None:
        image = self.repository.get_image(public_id)
        if not image:
            raise ValueError("Gallery image not found.")

        self.media.delete_image(image.cloudinary_public_id)
        self.repository.delete_image(image)

    def list_images(
        self,
        *,
        album_public_id: str,
        page: int = 1,
        page_size: int = 30,
        active_only: bool = True,
    ):
        self._validate_pagination(page, page_size)

        album = self.get_album(album_public_id)

        return self.repository.list_images(
            album.id,
            active_only=active_only,
            offset=(page - 1) * page_size,
            limit=page_size,
        )

    @staticmethod
    def _validate_pagination(page: int, page_size: int):
        if page < 1:
            raise ValueError("Page must be greater than zero.")
        if not 1 <= page_size <= 100:
            raise ValueError("Page size must be between 1 and 100.")
