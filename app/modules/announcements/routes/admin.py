
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.admin.auth.security.dependencies import require_permission

from app.modules.announcements.schemas.announcement import (
    AnnouncementCreate,
    AnnouncementUpdate,
    AnnouncementStatusUpdate,
    AnnouncementResponse,
    AnnouncementListResponse,
)
from app.modules.announcements.services.announcement import (
    AnnouncementService,
)


router = APIRouter(
    prefix="/admin/announcements",
    tags=["Admin - Announcements"],
)


# ============================================================
# ADMIN: CREATE ANNOUNCEMENT
# ============================================================

@router.post(
    "",
    response_model=AnnouncementResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(
            require_permission(
                permission_name="create_announcement"
            )
        )
    ],
)
def create_announcement(
    payload: AnnouncementCreate,
    db: Session = Depends(get_db),
):
    service = AnnouncementService(db)

    try:
        data = payload.model_dump(mode="json")

        # Keep datetime objects for SQLAlchemy DateTime columns.
        data["start_at"] = payload.start_at
        data["end_at"] = payload.end_at

        announcement = service.create(data)

        db.commit()
        db.refresh(announcement)

        return announcement

    except ValueError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


# ============================================================
# ADMIN: LIST ANNOUNCEMENTS
# ============================================================

@router.get(
    "",
    response_model=AnnouncementListResponse,
    dependencies=[
        Depends(
            require_permission(
                permission_name="view_announcements"
            )
        )
    ],
)
def list_announcements(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    is_active: bool | None = None,
    db: Session = Depends(get_db),
):
    service = AnnouncementService(db)

    items, total = service.list_all(
        page=page,
        page_size=page_size,
        is_active=is_active,
    )

    return AnnouncementListResponse(
        items=items,
        total=total,
    )


# ============================================================
# ADMIN: GET SINGLE ANNOUNCEMENT
# ============================================================

@router.get(
    "/{public_id}",
    response_model=AnnouncementResponse,
    dependencies=[
        Depends(
            require_permission(
                permission_name="view_announcements"
            )
        )
    ],
)
def get_announcement(
    public_id: str,
    db: Session = Depends(get_db),
):
    service = AnnouncementService(db)

    try:
        return service.get(public_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


# ============================================================
# ADMIN: UPDATE ANNOUNCEMENT
# ============================================================

@router.patch(
    "/{public_id}",
    response_model=AnnouncementResponse,
    dependencies=[
        Depends(
            require_permission(
                permission_name="update_announcement"
            )
        )
    ],
)
def update_announcement(
    public_id: str,
    payload: AnnouncementUpdate,
    db: Session = Depends(get_db),
):
    service = AnnouncementService(db)

    try:
        data = payload.model_dump(
            exclude_unset=True,
            mode="json",
        )

        # Preserve datetime types for SQLAlchemy.
        if "start_at" in data:
            data["start_at"] = payload.start_at

        if "end_at" in data:
            data["end_at"] = payload.end_at

        announcement = service.update(
            public_id=public_id,
            data=data,
        )

        db.commit()
        db.refresh(announcement)

        return announcement

    except ValueError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


# ============================================================
# ADMIN: ACTIVATE / DEACTIVATE
# ============================================================

@router.patch(
    "/{public_id}/status",
    response_model=AnnouncementResponse,
    dependencies=[
        Depends(
            require_permission(
                permission_name="update_announcement"
            )
        )
    ],
)
def update_announcement_status(
    public_id: str,
    payload: AnnouncementStatusUpdate,
    db: Session = Depends(get_db),
):
    service = AnnouncementService(db)

    try:
        announcement = service.update_status(
            public_id=public_id,
            is_active=payload.is_active,
        )

        db.commit()
        db.refresh(announcement)

        return announcement

    except ValueError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


# ============================================================
# ADMIN: DELETE ANNOUNCEMENT
# ============================================================

@router.delete(
    "/{public_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[
        Depends(
            require_permission(
                permission_name="delete_announcement"
            )
        )
    ],
)
def delete_announcement(
    public_id: str,
    db: Session = Depends(get_db),
):
    service = AnnouncementService(db)

    try:
        service.delete(public_id)
        db.commit()

    except ValueError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
