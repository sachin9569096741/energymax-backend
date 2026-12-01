
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, ConfigDict


class NewsCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    slug: str = Field(min_length=2, max_length=255)
    summary: str | None = None
    content: str = Field(min_length=1)
    status: str = "draft"
    is_featured: bool = False
    seo_title: str | None = None
    seo_description: str | None = None


class NewsUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=255)
    slug: str | None = Field(default=None, max_length=255)
    summary: str | None = None
    content: str | None = None
    status: str | None = None
    is_featured: bool | None = None
    is_active: bool | None = None
    seo_title: str | None = None
    seo_description: str | None = None


class NewsImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    public_id: str
    image_url: str
    alt_text: str | None
    display_order: int
    is_cover: bool
    is_active: bool
    created_at: datetime


class NewsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    public_id: str
    title: str
    slug: str
    summary: str | None
    content: str
    status: str
    is_featured: bool
    is_active: bool
    seo_title: str | None
    seo_description: str | None
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime
    images: list[NewsImageResponse] = Field(default_factory=list)


class NewsListResponse(BaseModel):
    items: list[NewsResponse]
    total: int
    page: int
    page_size: int
