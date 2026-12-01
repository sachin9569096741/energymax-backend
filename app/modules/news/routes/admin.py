
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.media_upload import MediaUploadService
from app.modules.admin.auth.security.dependencies import require_permission
from app.modules.news.services.news import NewsService
from app.modules.news.schemas.news import NewsCreate, NewsUpdate, NewsResponse, NewsListResponse, NewsImageResponse


router = APIRouter(prefix="/admin/news", tags=["Admin - News"])


@router.post("", response_model=NewsResponse,
    dependencies=[Depends(require_permission(permission_name="create_news"))])
def create_news(payload: NewsCreate, db: Session = Depends(get_db)):
    try:
        return NewsService(db).create_news(data=payload.model_dump())
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("", response_model=NewsListResponse,
    dependencies=[Depends(require_permission(permission_name="update_news"))])
def list_news(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    is_active: bool | None = None,
    is_featured: bool | None = None,
    db: Session = Depends(get_db),
):
    try:
        items, total = NewsService(db).list_news(
            page=page,
            page_size=page_size,
            status=status,
            is_active=is_active,
            is_featured=is_featured,
        )
        return {
            "items": items, "total": total,
            "page": page, "page_size": page_size,
        }
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/{public_id}", response_model=NewsResponse,
    dependencies=[Depends(require_permission(permission_name="update_news"))])
def get_news(public_id: str, db: Session = Depends(get_db)):
    try:
        return NewsService(db).get_news(public_id)
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.patch("/{public_id}", response_model=NewsResponse,
    dependencies=[Depends(require_permission(permission_name="update_news"))])
def update_news(public_id: str, payload: NewsUpdate, db: Session = Depends(get_db)):
    try:
        data = payload.model_dump(exclude_unset=True)
        return NewsService(db).update_news(public_id=public_id, data=data)
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.delete("/{public_id}",
    dependencies=[Depends(require_permission(permission_name="delete_news"))])
def delete_news(public_id: str, db: Session = Depends(get_db)):
    try:
        NewsService(db).delete_news(public_id)
        return {"message": "News archived successfully."}
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.post("/{public_id}/images", response_model=NewsImageResponse,
    dependencies=[Depends(require_permission(permission_name="upload_news_image"))])
async def upload_news_image(
    public_id: str,
    file: UploadFile = File(...),
    alt_text: str | None = Form(None),
    display_order: int = Form(0, ge=0),
    is_cover: bool = Form(False),
    db: Session = Depends(get_db),
):
    try:
        return await NewsService(db).upload_image(
            public_id=public_id,
            file=file,
            alt_text=alt_text,
            display_order=display_order,
            is_cover=is_cover,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.delete("/images/{image_public_id}",
    dependencies=[Depends(require_permission(permission_name="delete_news"))])
def delete_news_image(image_public_id: str, db: Session = Depends(get_db)):
    try:
        NewsService(db).delete_image(image_public_id)
        return {"message": "News image deleted successfully."}
    except ValueError as exc:
        raise HTTPException(404, str(exc))
