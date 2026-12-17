
"""add project deadline

Revision ID: 6c19b02c9897
Revises: aea1440b0ca7
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "6c19b02c9897"
down_revision: Union[str, Sequence[str], None] = "aea1440b0ca7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "projects",
        sa.Column(
            "deadline",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )


def downgrade() -> None:
    op.drop_column("projects", "deadline")
