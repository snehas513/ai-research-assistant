"""enable pgvector extension

Revision ID: 0c6c60589bb1
Revises: f9ae56e9c231
Create Date: 2026-11-27 04:08:23.031123

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0c6c60589bb1'
down_revision: Union[str, Sequence[str], None] = 'f9ae56e9c231'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")


def downgrade() -> None:
    op.execute("DROP EXTENSION IF EXISTS vector")