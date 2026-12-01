
from fastapi import (
    APIRouter, Depends, HTTPException, Query,
    UploadFile, File,
)
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.admin.auth.security.dependencies import require_permission
from app.modules.gallery.services.gallery import GalleryService
from app.modules.gallery.schemas.gallery import (
    GalleryAlbumCreate,
    GalleryAlbumUpdate,
    GalleryAlbumResponse,
    GalleryAlbumDetailResponse,
    GalleryImageResponse,
    GalleryImageUpdate,
    GalleryImageListResponse,
    GalleryBulkUploadResponse,
)


router = APIRouter(prefix="/admin/gallery", tags=["Admin - Gallery"])


@router.post(
    "/albums",
    response_model=GalleryAlbumResponse,
    dependencies=[Depends(require_permission(permission_name="create_gallery"))],
)
def create_album(payload: GalleryAlbumCreate, db: Session = Depends(get_db)):
    try:
        return GalleryService(db).create_album(data=payload.model_dump())
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get(
    "/albums",
    response_model=list[GalleryAlbumResponse],
    dependencies=[Depends(require_permission(permission_name="update_gallery"))],
)
def list_albums(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_published: bool | None = None,
    is_active: bool | None = None,
    db: Session = Depends(get_db),
):
    try:
        items, total = GalleryService(db).list_albums(
            page=page,
            page_size=page_size,
            is_published=is_published,
            is_active=is_active,
        )
        return items
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get(
    "/albums/{public_id}",
    response_model=GalleryAlbumDetailResponse,
    dependencies=[Depends(require_permission(permission_name="update_gallery"))],
)
def get_album(public_id: str, db: Session = Depends(get_db)):
    try:
        return GalleryService(db).get_album(public_id)
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.patch(
    "/albums/{public_id}",
    response_model=GalleryAlbumResponse,
    dependencies=[Depends(require_permission(permission_name="update_gallery"))],
)
def update_album(
    public_id: str,
    payload: GalleryAlbumUpdate,
    db: Session = Depends(get_db),
):
    try:
        return GalleryService(db).update_album(
            public_id=public_id,
            data=payload.model_dump(exclude_unset=True),
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.post(
    "/albums/{public_id}/images",
    response_model=GalleryBulkUploadResponse,
    dependencies=[Depends(require_permission(permission_name="upload_gallery_image"))],
)
async def bulk_upload_images(
    public_id: str,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    try:
        return await GalleryService(db).bulk_upload(
            album_public_id=public_id,
            files=files,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get(
    "/albums/{public_id}/images",
    response_model=GalleryImageListResponse,
    dependencies=[Depends(require_permission(permission_name="update_gallery"))],
)
def list_album_images(
    public_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    db: Session = Depends(get_db),
):
    try:
        items, total = GalleryService(db).list_images(
            album_public_id=public_id,
            page=page,
            page_size=page_size,
            active_only=False,
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.patch(
    "/images/{image_public_id}",
    response_model=GalleryImageResponse,
    dependencies=[Depends(require_permission(permission_name="update_gallery"))],
)
def update_gallery_image(
    image_public_id: str,
    payload: GalleryImageUpdate,
    db: Session = Depends(get_db),
):
    try:
        return GalleryService(db).update_image(
            image_public_id,
            payload.model_dump(exclude_unset=True),
        )
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.patch(
    "/images/{image_public_id}/cover",
    response_model=GalleryImageResponse,
    dependencies=[Depends(require_permission(permission_name="update_gallery"))],
)
def set_gallery_cover(image_public_id: str, db: Session = Depends(get_db)):
    try:
        return GalleryService(db).set_cover(image_public_id)
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.delete(
    "/images/{image_public_id}",
    dependencies=[Depends(require_permission(permission_name="delete_gallery"))],
)
def delete_gallery_image(image_public_id: str, db: Session = Depends(get_db)):
    try:
        GalleryService(db).delete_image(image_public_id)
        return {"message": "Gallery image deleted successfully."}
    except ValueError as exc:
        raise HTTPException(404, str(exc))
