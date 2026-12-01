
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.announcements.models.announcement import Announcement


class AnnouncementRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, announcement: Announcement) -> Announcement:
        self.db.add(announcement)
        self.db.flush()
        self.db.refresh(announcement)
        return announcement

    def get_by_public_id(
        self,
        public_id: str,
    ) -> Announcement | None:
        statement = select(Announcement).where(
            Announcement.public_id == public_id
        )
        return self.db.scalar(statement)

    def list_all(
        self,
        *,
        offset: int = 0,
        limit: int = 20,
        is_active: bool | None = None,
    ) -> tuple[list[Announcement], int]:

        statement = select(Announcement)
        count_statement = select(
            func.count()
        ).select_from(Announcement)

        if is_active is not None:
            statement = statement.where(
                Announcement.is_active == is_active
            )
            count_statement = count_statement.where(
                Announcement.is_active == is_active
            )

        statement = (
            statement
            .order_by(
                Announcement.priority.desc(),
                Announcement.created_at.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        items = list(self.db.scalars(statement).all())
        total = self.db.scalar(count_statement) or 0

        return items, total

    def get_active_for_public(self) -> list[Announcement]:
        now = datetime.now(timezone.utc)

        statement = (
            select(Announcement)
            .where(
                Announcement.is_active.is_(True),
                (
                    (Announcement.start_at.is_(None))
                    | (Announcement.start_at <= now)
                ),
                (
                    (Announcement.end_at.is_(None))
                    | (Announcement.end_at > now)
                ),
            )
            .order_by(
                Announcement.priority.desc(),
                Announcement.created_at.desc(),
            )
        )

        return list(self.db.scalars(statement).all())

    def update(self, announcement: Announcement) -> Announcement:
        self.db.flush()
        self.db.refresh(announcement)
        return announcement

    def delete(self, announcement: Announcement) -> None:
        self.db.delete(announcement)
        self.db.flush()
