"""Add site_setting and activate existing users

Revision ID: c91d3e5a7f20
Revises: b42654a2570c
Create Date: 2026-11-12 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c91d3e5a7f20'
down_revision: Union[str, Sequence[str], None] = 'b42654a2570c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('site_setting',
    sa.Column('key', sa.String(length=64), nullable=False),
    sa.Column('value', sa.Text(), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('key')
    )
    # Antes los registros se creaban inactivos; no dejamos fuera a los existentes
    op.execute("UPDATE user_account SET is_active = true")


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('site_setting')
