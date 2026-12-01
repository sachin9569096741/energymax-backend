
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class GalleryAlbumCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    slug: str = Field(min_length=2, max_length=255)
    description: str | None = None


class GalleryAlbumUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=255)
    slug: str | None = Field(default=None, max_length=255)
    description: str | None = None
    is_published: bool | None = None
    is_active: bool | None = None


class GalleryImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    public_id: str
    image_url: str
    caption: str | None
    alt_text: str | None
    display_order: int
    is_cover: bool
    is_active: bool
    created_at: datetime


class GalleryAlbumResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    public_id: str
    title: str
    slug: str
    description: str | None
    is_published: bool
    is_active: bool
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime


class GalleryAlbumDetailResponse(GalleryAlbumResponse):
    images: list[GalleryImageResponse] = Field(default_factory=list)


class GalleryImageUpdate(BaseModel):
    caption: str | None = Field(default=None, max_length=500)
    alt_text: str | None = Field(default=None, max_length=255)
    display_order: int | None = Field(default=None, ge=0)
    is_active: bool | None = None


class GalleryImageListResponse(BaseModel):
    items: list[GalleryImageResponse]
    total: int
    page: int
    page_size: int


class GalleryImageOrderItem(BaseModel):
    public_id: str
    display_order: int = Field(ge=0)


class GalleryImageReorderRequest(BaseModel):
    items: list[GalleryImageOrderItem] = Field(min_length=1)


class GalleryBulkUploadResponse(BaseModel):
    uploaded: int
    failed: int
    items: list[GalleryImageResponse]
    errors: list[str]
