
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.blog.services.blog import BlogService
from app.modules.blog.schemas.blog import BlogResponse, BlogListResponse


router = APIRouter(prefix="/blogs", tags=["Public - Blogs"])


@router.get("", response_model=BlogListResponse)
def public_blogs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: str | None = None,
    db: Session = Depends(get_db),
):
    try:
        items, total = BlogService(db).list_blogs(
            page=page,
            page_size=page_size,
            status="published",
            is_active=True,
            category=category,
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/{slug}", response_model=BlogResponse)
def public_blog_detail(slug: str, db: Session = Depends(get_db)):
    blog = BlogService(db).repository.get_by_slug(slug)

    if not blog or not blog.is_active or blog.status != "published":
        raise HTTPException(404, "Blog not found.")

    return blog
