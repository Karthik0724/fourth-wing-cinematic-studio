"""Create scenes table."""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_scenes"
down_revision: Union[str, None] = "0002_chapters"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "scenes",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("chapter_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("scene_number", sa.Integer(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("location", sa.String(length=200), nullable=True),
        sa.Column("mood", sa.String(length=100), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["chapter_id"], ["chapters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("chapter_id", "scene_number", name="uq_scenes_chapter_scene_number"),
    )
    op.create_index("ix_scenes_chapter_id", "scenes", ["chapter_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_scenes_chapter_id", table_name="scenes")
    op.drop_table("scenes")
