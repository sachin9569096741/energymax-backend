
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.admin.auth.security.dependencies import require_permission
from app.modules.blog.services.blog import BlogService
from app.modules.blog.schemas.blog import BlogCreate, BlogUpdate, BlogResponse, BlogListResponse, BlogImageResponse


router = APIRouter(prefix="/admin/blogs", tags=["Admin - Blogs"])


@router.post("", response_model=BlogResponse,
    dependencies=[Depends(require_permission(permission_name="create_blog"))])
def create_blog(payload: BlogCreate, db: Session = Depends(get_db)):
    try:
        return BlogService(db).create_blog(data=payload.model_dump())
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("", response_model=BlogListResponse,
    dependencies=[Depends(require_permission(permission_name="update_blog"))])
def list_blogs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    is_active: bool | None = None,
    is_featured: bool | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
):
    try:
        items, total = BlogService(db).list_blogs(
            page=page,
            page_size=page_size,
            status=status,
            is_active=is_active,
            is_featured=is_featured,
            category=category,
        )
        return {
            "items": items, "total": total,
            "page": page, "page_size": page_size,
        }
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/{public_id}", response_model=BlogResponse,
    dependencies=[Depends(require_permission(permission_name="update_blog"))])
def get_blog(public_id: str, db: Session = Depends(get_db)):
    try:
        return BlogService(db).get_blog(public_id)
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.patch("/{public_id}", response_model=BlogResponse,
    dependencies=[Depends(require_permission(permission_name="update_blog"))])
def update_blog(public_id: str, payload: BlogUpdate, db: Session = Depends(get_db)):
    try:
        return BlogService(db).update_blog(
            public_id=public_id,
            data=payload.model_dump(exclude_unset=True),
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.delete("/{public_id}",
    dependencies=[Depends(require_permission(permission_name="delete_blog"))])
def delete_blog(public_id: str, db: Session = Depends(get_db)):
    try:
        BlogService(db).delete_blog(public_id)
        return {"message": "Blog archived successfully."}
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.post("/{public_id}/images", response_model=BlogImageResponse,
    dependencies=[Depends(require_permission(permission_name="upload_blog_image"))])
async def upload_blog_image(
    public_id: str,
    file: UploadFile = File(...),
    alt_text: str | None = Form(None),
    display_order: int = Form(0, ge=0),
    is_cover: bool = Form(False),
    db: Session = Depends(get_db),
):
    try:
        return await BlogService(db).upload_image(
            public_id=public_id,
            file=file,
            alt_text=alt_text,
            display_order=display_order,
            is_cover=is_cover,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.delete("/images/{image_public_id}",
    dependencies=[Depends(require_permission(permission_name="delete_blog"))])
def delete_blog_image(image_public_id: str, db: Session = Depends(get_db)):
    try:
        BlogService(db).delete_image(image_public_id)
        return {"message": "Blog image deleted successfully."}
    except ValueError as exc:
        raise HTTPException(404, str(exc))
