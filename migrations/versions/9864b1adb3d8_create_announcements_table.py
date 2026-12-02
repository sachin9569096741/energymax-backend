
"""create announcements table

Revision ID: 9864b1adb3d8
Revises: d0585e8b32f6
Create Date: 2026-12-02

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "9864b1adb3d8"
down_revision: Union[str, Sequence[str], None] = "d0585e8b32f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create announcements table."""

    op.create_table(
        "announcements",

        sa.Column(
            "id",
            sa.Integer(),
            autoincrement=True,
            nullable=False,
        ),

        sa.Column(
            "public_id",
            sa.String(length=36),
            nullable=False,
        ),

        sa.Column(
            "title",
            sa.String(length=200),
            nullable=False,
        ),

        sa.Column(
            "message",
            sa.Text(),
            nullable=False,
        ),

        sa.Column(
            "announcement_type",
            sa.String(length=30),
            nullable=False,
        ),

        sa.Column(
            "image_url",
            sa.String(length=1000),
            nullable=True,
        ),

        sa.Column(
            "button_text",
            sa.String(length=100),
            nullable=True,
        ),

        sa.Column(
            "button_url",
            sa.String(length=1000),
            nullable=True,
        ),

        sa.Column(
            "priority",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
        ),

        sa.Column(
            "start_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),

        sa.Column(
            "end_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),

        sa.PrimaryKeyConstraint("id"),
    )

    # Unique public ID index
    op.create_index(
        "ix_announcements_public_id",
        "announcements",
        ["public_id"],
        unique=True,
    )

    # Active announcement index
    op.create_index(
        "ix_announcements_is_active",
        "announcements",
        ["is_active"],
        unique=False,
    )

    # Active + priority composite index
    op.create_index(
        "ix_announcements_active_priority",
        "announcements",
        ["is_active", "priority"],
        unique=False,
    )

    # Scheduling index
    op.create_index(
        "ix_announcements_schedule",
        "announcements",
        ["start_at", "end_at"],
        unique=False,
    )


def downgrade() -> None:
    """Remove announcements table only."""

    op.drop_index(
        "ix_announcements_schedule",
        table_name="announcements",
    )

    op.drop_index(
        "ix_announcements_active_priority",
        table_name="announcements",
    )

    op.drop_index(
        "ix_announcements_is_active",
        table_name="announcements",
    )

    op.drop_index(
        "ix_announcements_public_id",
        table_name="announcements",
    )

    op.drop_table("announcements")
