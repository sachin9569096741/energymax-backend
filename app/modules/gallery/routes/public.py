
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.gallery.services.gallery import GalleryService
from app.modules.gallery.schemas.gallery import (
    GalleryAlbumResponse,
    GalleryAlbumDetailResponse,
    GalleryImageListResponse,
)


router = APIRouter(prefix="/gallery", tags=["Public - Gallery"])


@router.get("/albums", response_model=list[GalleryAlbumResponse])
def public_albums(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    try:
        items, _ = GalleryService(db).list_albums(
            page=page,
            page_size=page_size,
            is_published=True,
            is_active=True,
        )
        return items
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/albums/{slug}", response_model=GalleryAlbumDetailResponse)
def public_album_detail(slug: str, db: Session = Depends(get_db)):
    album = GalleryService(db).repository.get_album_by_slug(slug)

    if not album or not album.is_active or not album.is_published:
        raise HTTPException(404, "Gallery album not found.")

    album.images = [
        image for image in album.images
        if image.is_active
    ]

    return album


@router.get(
    "/albums/{slug}/images",
    response_model=GalleryImageListResponse,
)
def public_album_images(
    slug: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    db: Session = Depends(get_db),
):
    service = GalleryService(db)
    album = service.repository.get_album_by_slug(slug)

    if not album or not album.is_active or not album.is_published:
        raise HTTPException(404, "Gallery album not found.")

    try:
        items, total = service.list_images(
            album_public_id=album.public_id,
            page=page,
            page_size=page_size,
            active_only=True,
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    except ValueError as exc:
        raise HTTPException(400, str(exc))
