"""Create shots table."""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0004_shots"
down_revision: Union[str, None] = "0003_scenes"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "shots",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("scene_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("shot_number", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("shot_type", sa.String(length=80), nullable=True),
        sa.Column("camera_angle", sa.String(length=80), nullable=True),
        sa.Column("camera_movement", sa.String(length=80), nullable=True),
        sa.Column("composition", sa.Text(), nullable=True),
        sa.Column("duration_seconds", sa.Float(), nullable=True),
        sa.Column("focal_length_mm", sa.Float(), nullable=True),
        sa.Column("lens_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["scene_id"], ["scenes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("scene_id", "shot_number", name="uq_shots_scene_shot_number"),
    )
    op.create_index("ix_shots_scene_id", "shots", ["scene_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_shots_scene_id", table_name="shots")
    op.drop_table("shots")
