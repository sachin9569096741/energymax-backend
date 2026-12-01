
from io import BytesIO

import cloudinary.uploader
from fastapi import UploadFile

import app.core.cloudinary  # Initialize Cloudinary configuration


class MediaUploadService:
    ALLOWED_CONTENT_TYPES = {
        "image/jpeg",
        "image/png",
        "image/webp",
    }

    MAX_FILE_SIZE = 5 * 1024 * 1024

    @staticmethod
    def validate_signature(data: bytes, content_type: str) -> bool:
        if content_type == "image/jpeg":
            return data.startswith(b"\xff\xd8\xff")
        if content_type == "image/png":
            return data.startswith(b"\x89PNG\r\n\x1a\n")
        if content_type == "image/webp":
            return (
                len(data) >= 12
                and data.startswith(b"RIFF")
                and data[8:12] == b"WEBP"
            )
        return False

    async def upload_image(
        self,
        file: UploadFile,
        *,
        folder: str,
    ) -> dict[str, str]:

        if file.content_type not in self.ALLOWED_CONTENT_TYPES:
            raise ValueError("Only JPEG, PNG and WEBP images are allowed.")

        contents = await file.read()

        if not contents:
            raise ValueError("Uploaded image is empty.")

        if len(contents) > self.MAX_FILE_SIZE:
            raise ValueError("Image size cannot exceed 5 MB.")

        if not self.validate_signature(contents, file.content_type):
            raise ValueError("Invalid image file content.")

        try:
            result = cloudinary.uploader.upload(
                BytesIO(contents),
                folder=folder,
                resource_type="image",
                overwrite=False,
            )
        except Exception as exc:
            raise ValueError("Cloudinary image upload failed.") from exc

        if not result.get("secure_url") or not result.get("public_id"):
            raise ValueError("Invalid Cloudinary response.")

        return {
            "image_url": result["secure_url"],
            "cloudinary_public_id": result["public_id"],
        }

    def delete_image(self, public_id: str) -> None:
        if not public_id:
            raise ValueError("Cloudinary public ID is required.")

        try:
            result = cloudinary.uploader.destroy(
                public_id,
                resource_type="image",
                invalidate=True,
            )
        except Exception as exc:
            raise ValueError("Cloudinary image deletion failed.") from exc

        if result.get("result") not in {"ok", "not found"}:
            raise ValueError("Cloudinary could not delete the image.")
