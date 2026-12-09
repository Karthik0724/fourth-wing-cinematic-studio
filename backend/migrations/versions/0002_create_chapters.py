"""Create chapters table."""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_chapters"
down_revision: Union[str, None] = "0001_projects"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "chapters",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("project_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("chapter_number", sa.Integer(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "project_id",
            "chapter_number",
            name="uq_chapters_project_chapter_number",
        ),
    )
    op.create_index(
        "ix_chapters_project_id",
        "chapters",
        ["project_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_chapters_project_id", table_name="chapters")
    op.drop_table("chapters")
