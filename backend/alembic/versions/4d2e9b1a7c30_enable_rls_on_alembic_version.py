"""enable rls on alembic_version

Supabase exposes the public schema through its Data API. With RLS on and no policies,
anon and authenticated keys can't read or change Alembic's version row; the migration
role owns the table and is unaffected.

Revision ID: 4d2e9b1a7c30
Revises: 3c81ca3fef26
Create Date: 2026-12-17 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "4d2e9b1a7c30"
down_revision: Union[str, Sequence[str], None] = "3c81ca3fef26"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("ALTER TABLE alembic_version ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("ALTER TABLE alembic_version DISABLE ROW LEVEL SECURITY")
