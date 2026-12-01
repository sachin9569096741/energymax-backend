
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db

from app.modules.announcements.schemas.announcement import (
    AnnouncementResponse,
)
from app.modules.announcements.services.announcement import (
    AnnouncementService,
)


router = APIRouter(
    prefix="/announcements",
    tags=["Public - Announcements"],
)


@router.get(
    "/active",
    response_model=list[AnnouncementResponse],
)
def get_active_announcements(
    db: Session = Depends(get_db),
):
    """
    Return eligible announcements ordered by priority.

    The frontend displays the first announcement that the
    visitor has not dismissed.
    """
    service = AnnouncementService(db)

    return service.get_public_announcements()
