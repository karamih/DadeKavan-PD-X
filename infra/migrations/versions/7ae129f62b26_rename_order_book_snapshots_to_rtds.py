"""rename order book snapshots to RTDS

Revision ID: 7ae129f62b26
Revises: e885e31524e3
Create Date: 2026-12-15 11:23:59.911261

"""

from typing import Sequence, Union

from alembic import op


revision: str = "7ae129f62b26"
down_revision: Union[str, Sequence[str], None] = "e885e31524e3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.rename_table(
        "order_book_snapshots",
        "RTDS",
    )


def downgrade() -> None:
    op.rename_table(
        "RTDS",
        "order_book_snapshots",
    )
