"""phone number column add to users table

Revision ID: a68ee2fb15b0
Revises: 
Create Date: 2026-12-20 08:40:37.471550

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a68ee2fb15b0'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users', sa.Column('phone_number', sa.String(11), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    pass
