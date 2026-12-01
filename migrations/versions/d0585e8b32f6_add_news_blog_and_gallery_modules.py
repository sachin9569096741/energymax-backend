
"""add news blog and gallery modules

Revision ID: d0585e8b32f6
Revises: d5f5e7de9ebc
Create Date: 2026-12-01 17:41:45.685908
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d0585e8b32f6"
down_revision: Union[str, Sequence[str], None] = "d5f5e7de9ebc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # =========================================================
    # NEWS
    # =========================================================

    op.create_table(
        "news",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("public_id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("is_featured", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("seo_title", sa.String(length=255), nullable=True),
        sa.Column("seo_description", sa.String(length=500), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index("ix_news_public_id", "news", ["public_id"], unique=True)
    op.create_index("ix_news_slug", "news", ["slug"], unique=True)
    op.create_index("ix_news_status", "news", ["status"], unique=False)
    op.create_index(
        "ix_news_publication",
        "news",
        ["status", "is_active", "published_at"],
        unique=False,
    )

    op.create_table(
        "news_images",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("public_id", sa.String(length=36), nullable=False),
        sa.Column("news_id", sa.Integer(), nullable=False),
        sa.Column("image_url", sa.String(length=500), nullable=False),
        sa.Column("cloudinary_public_id", sa.String(length=500), nullable=False),
        sa.Column("alt_text", sa.String(length=255), nullable=True),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.Column("is_cover", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["news_id"],
            ["news.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("cloudinary_public_id"),
    )

    op.create_index(
        "ix_news_images_public_id",
        "news_images",
        ["public_id"],
        unique=True,
    )
    op.create_index(
        "ix_news_images_news_id",
        "news_images",
        ["news_id"],
        unique=False,
    )

    # =========================================================
    # BLOG
    # =========================================================

    op.create_table(
        "blogs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("public_id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("author", sa.String(length=150), nullable=True),
        sa.Column("category", sa.String(length=100), nullable=True),
        sa.Column("tags", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("is_featured", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("reading_time_minutes", sa.Integer(), nullable=False),
        sa.Column("seo_title", sa.String(length=255), nullable=True),
        sa.Column("seo_description", sa.String(length=500), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index("ix_blogs_public_id", "blogs", ["public_id"], unique=True)
    op.create_index("ix_blogs_slug", "blogs", ["slug"], unique=True)
    op.create_index("ix_blogs_status", "blogs", ["status"], unique=False)
    op.create_index(
        "ix_blogs_publication",
        "blogs",
        ["status", "is_active", "published_at"],
        unique=False,
    )

    op.create_table(
        "blog_images",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("public_id", sa.String(length=36), nullable=False),
        sa.Column("blog_id", sa.Integer(), nullable=False),
        sa.Column("image_url", sa.String(length=500), nullable=False),
        sa.Column("cloudinary_public_id", sa.String(length=500), nullable=False),
        sa.Column("alt_text", sa.String(length=255), nullable=True),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.Column("is_cover", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["blog_id"],
            ["blogs.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("cloudinary_public_id"),
    )

    op.create_index(
        "ix_blog_images_public_id",
        "blog_images",
        ["public_id"],
        unique=True,
    )
    op.create_index(
        "ix_blog_images_blog_id",
        "blog_images",
        ["blog_id"],
        unique=False,
    )

    # =========================================================
    # GALLERY ALBUMS
    # =========================================================

    op.create_table(
        "gallery_albums",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("public_id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_published", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_gallery_albums_public_id",
        "gallery_albums",
        ["public_id"],
        unique=True,
    )
    op.create_index(
        "ix_gallery_albums_slug",
        "gallery_albums",
        ["slug"],
        unique=True,
    )
    op.create_index(
        "ix_gallery_album_visibility",
        "gallery_albums",
        ["is_active", "is_published"],
        unique=False,
    )

    # =========================================================
    # GALLERY IMAGES
    # =========================================================

    op.create_table(
        "gallery_images",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("public_id", sa.String(length=36), nullable=False),
        sa.Column("album_id", sa.Integer(), nullable=False),
        sa.Column("image_url", sa.String(length=500), nullable=False),
        sa.Column("cloudinary_public_id", sa.String(length=500), nullable=False),
        sa.Column("caption", sa.String(length=500), nullable=True),
        sa.Column("alt_text", sa.String(length=255), nullable=True),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.Column("is_cover", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["album_id"],
            ["gallery_albums.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("cloudinary_public_id"),
    )

    op.create_index(
        "ix_gallery_images_public_id",
        "gallery_images",
        ["public_id"],
        unique=True,
    )
    op.create_index(
        "ix_gallery_images_album_id",
        "gallery_images",
        ["album_id"],
        unique=False,
    )
    op.create_index(
        "ix_gallery_image_album_order",
        "gallery_images",
        ["album_id", "display_order"],
        unique=False,
    )


def downgrade() -> None:

    # Reverse dependency order

    op.drop_index(
        "ix_gallery_image_album_order",
        table_name="gallery_images",
    )
    op.drop_index(
        "ix_gallery_images_album_id",
        table_name="gallery_images",
    )
    op.drop_index(
        "ix_gallery_images_public_id",
        table_name="gallery_images",
    )
    op.drop_table("gallery_images")

    op.drop_index(
        "ix_gallery_album_visibility",
        table_name="gallery_albums",
    )
    op.drop_index(
        "ix_gallery_albums_slug",
        table_name="gallery_albums",
    )
    op.drop_index(
        "ix_gallery_albums_public_id",
        table_name="gallery_albums",
    )
    op.drop_table("gallery_albums")

    op.drop_index("ix_blog_images_blog_id", table_name="blog_images")
    op.drop_index("ix_blog_images_public_id", table_name="blog_images")
    op.drop_table("blog_images")

    op.drop_index("ix_blogs_publication", table_name="blogs")
    op.drop_index("ix_blogs_status", table_name="blogs")
    op.drop_index("ix_blogs_slug", table_name="blogs")
    op.drop_index("ix_blogs_public_id", table_name="blogs")
    op.drop_table("blogs")

    op.drop_index("ix_news_images_news_id", table_name="news_images")
    op.drop_index("ix_news_images_public_id", table_name="news_images")
    op.drop_table("news_images")

    op.drop_index("ix_news_publication", table_name="news")
    op.drop_index("ix_news_status", table_name="news")
    op.drop_index("ix_news_slug", table_name="news")
    op.drop_index("ix_news_public_id", table_name="news")
    op.drop_table("news")
