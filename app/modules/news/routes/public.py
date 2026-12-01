
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.news.services.news import NewsService
from app.modules.news.schemas.news import NewsResponse, NewsListResponse


router = APIRouter(prefix="/news", tags=["Public - News"])


@router.get("", response_model=NewsListResponse)
def public_news(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    try:
        items, total = NewsService(db).list_news(
            page=page,
            page_size=page_size,
            status="published",
            is_active=True,
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/{slug}", response_model=NewsResponse)
def public_news_detail(slug: str, db: Session = Depends(get_db)):
    news = NewsService(db).repository.get_by_slug(slug)

    if not news or not news.is_active or news.status != "published":
        raise HTTPException(404, "News not found.")

    return news
