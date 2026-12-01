"""add conversation lookup indexes

Revision ID: e984f8d167c9
Revises: cdf253098e1a
Create Date: 2026-12-01 14:55:19.608406

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e984f8d167c9'
down_revision: Union[str, Sequence[str], None] = 'cdf253098e1a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "ix_conversations_document_id",
        "conversations",
        ["document_id"]
    )

    op.create_index(
        "ix_chat_messages_conversation_id",
        "chat_messages",
        ["conversation_id"]
    )


def downgrade() -> None:
    op.drop_index(
        "ix_chat_messages_conversation_id",
        table_name="chat_messages"
    )

    op.drop_index(
        "ix_conversations_document_id",
        table_name="conversations"
    )