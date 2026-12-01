
from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    model_validator,
)


AnnouncementType = Literal[
    "INFO",
    "SUCCESS",
    "WARNING",
    "PROMOTION",
]


class AnnouncementCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    message: str = Field(min_length=1)

    announcement_type: AnnouncementType = "INFO"

    image_url: HttpUrl | None = None

    button_text: str | None = Field(
        default=None,
        max_length=100,
    )

    button_url: HttpUrl | None = None

    priority: int = Field(default=0, ge=0, le=1000)

    is_active: bool = True

    start_at: datetime | None = None
    end_at: datetime | None = None

    @model_validator(mode="after")
    def validate_schedule(self):
        if (
            self.start_at is not None
            and self.end_at is not None
            and self.end_at <= self.start_at
        ):
            raise ValueError(
                "end_at must be later than start_at."
            )

        if bool(self.button_text) != bool(self.button_url):
            raise ValueError(
                "button_text and button_url must be provided together."
            )

        return self


class AnnouncementUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    message: str | None = Field(default=None, min_length=1)

    announcement_type: AnnouncementType | None = None

    image_url: HttpUrl | None = None

    button_text: str | None = Field(
        default=None,
        max_length=100,
    )

    button_url: HttpUrl | None = None

    priority: int | None = Field(default=None, ge=0, le=1000)

    is_active: bool | None = None

    start_at: datetime | None = None
    end_at: datetime | None = None

    @model_validator(mode="after")
    def validate_schedule(self):
        if (
            self.start_at is not None
            and self.end_at is not None
            and self.end_at <= self.start_at
        ):
            raise ValueError(
                "end_at must be later than start_at."
            )

        if (
            self.button_text is not None
            and self.button_url is None
        ):
            raise ValueError(
                "button_url is required when changing button_text."
            )

        if (
            self.button_url is not None
            and self.button_text is None
        ):
            raise ValueError(
                "button_text is required when changing button_url."
            )

        return self


class AnnouncementStatusUpdate(BaseModel):
    is_active: bool


class AnnouncementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    public_id: str
    title: str
    message: str
    announcement_type: str
    image_url: str | None
    button_text: str | None
    button_url: str | None
    priority: int
    is_active: bool
    start_at: datetime | None
    end_at: datetime | None
    created_at: datetime
    updated_at: datetime


class AnnouncementListResponse(BaseModel):
    items: list[AnnouncementResponse]
    total: int
