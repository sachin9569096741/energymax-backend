
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.modules.announcements.models.announcement import Announcement
from app.modules.announcements.repositories.announcement import (
    AnnouncementRepository,
)


class AnnouncementService:

    VALID_TYPES = {"INFO", "SUCCESS", "WARNING", "PROMOTION"}

    def __init__(self, db: Session):
        self.repository = AnnouncementRepository(db)

    @staticmethod
    def _validate_schedule(start_at, end_at):
        if start_at and end_at and end_at <= start_at:
            raise ValueError(
                "Announcement end time must be later than start time."
            )

    def create(self, data: dict) -> Announcement:
        self._validate_schedule(
            data.get("start_at"),
            data.get("end_at"),
        )

        announcement_type = data.get(
            "announcement_type",
            "INFO",
        )

        if announcement_type not in self.VALID_TYPES:
            raise ValueError("Invalid announcement type.")

        announcement = Announcement(**data)
        return self.repository.create(announcement)

    def get(self, public_id: str) -> Announcement:
        announcement = self.repository.get_by_public_id(public_id)

        if announcement is None:
            raise ValueError("Announcement not found.")

        return announcement

    def list_all(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        is_active: bool | None = None,
    ):
        if page < 1:
            raise ValueError("Page must be greater than zero.")

        if page_size < 1 or page_size > 100:
            raise ValueError("Page size must be between 1 and 100.")

        offset = (page - 1) * page_size

        return self.repository.list_all(
            offset=offset,
            limit=page_size,
            is_active=is_active,
        )

    def update(self, public_id: str, data: dict) -> Announcement:
        announcement = self.get(public_id)

        for field, value in data.items():
            setattr(announcement, field, value)

        self._validate_schedule(
            announcement.start_at,
            announcement.end_at,
        )

        if announcement.announcement_type not in self.VALID_TYPES:
            raise ValueError("Invalid announcement type.")

        return self.repository.update(announcement)

    def update_status(
        self,
        public_id: str,
        is_active: bool,
    ) -> Announcement:
        announcement = self.get(public_id)
        announcement.is_active = is_active

        return self.repository.update(announcement)

    def delete(self, public_id: str) -> None:
        announcement = self.get(public_id)
        self.repository.delete(announcement)

    def get_public_announcements(self) -> list[Announcement]:
        return self.repository.get_active_for_public()
