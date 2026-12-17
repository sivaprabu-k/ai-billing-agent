
"""add policy retrieval indexes

Revision ID: 4251571af5cf
Revises: 8795dd893fe7
"""

from typing import Sequence, Union

from alembic import op


revision: str = "4251571af5cf"
down_revision: Union[str, Sequence[str], None] = "8795dd893fe7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # HNSW index for cosine similarity search.
    op.execute("""
        CREATE INDEX ix_policy_chunks_embedding_hnsw
        ON policy_chunks
        USING hnsw (embedding vector_cosine_ops)
    """)

    # GIN index for PostgreSQL full-text search.
    op.execute("""
        CREATE INDEX ix_policy_chunks_content_fts
        ON policy_chunks
        USING gin (to_tsvector('english', content))
    """)


def downgrade() -> None:
    op.execute("""
        DROP INDEX IF EXISTS ix_policy_chunks_content_fts
    """)

    op.execute("""
        DROP INDEX IF EXISTS ix_policy_chunks_embedding_hnsw
    """)
