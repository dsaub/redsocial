"""Unique username and lower(email)

Revision ID: d3f8a1b2c4e6
Revises: c91d3e5a7f20
Create Date: 2026-11-12 11:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd3f8a1b2c4e6'
down_revision: Union[str, Sequence[str], None] = 'c91d3e5a7f20'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _duplicates(conn, expr: str) -> list[str]:
    rows = conn.execute(sa.text(
        f"SELECT {expr} AS v, count(*) FROM user_account GROUP BY {expr} HAVING count(*) > 1"
    )).fetchall()
    return [f"{r[0]!r} (x{r[1]})" for r in rows]


def upgrade() -> None:
    """Upgrade schema."""
    conn = op.get_bind()
    dup_users = _duplicates(conn, "username")
    dup_emails = _duplicates(conn, "lower(email)")
    if dup_users or dup_emails:
        raise RuntimeError(
            "No se puede crear la restricción de unicidad: hay datos duplicados en user_account. "
            "Resuélvelos a mano (la migración no borra datos). "
            f"Usernames duplicados: {dup_users or 'ninguno'}. "
            f"Emails duplicados (sin distinguir mayúsculas): {dup_emails or 'ninguno'}."
        )
    op.create_unique_constraint('uq_user_account_username', 'user_account', ['username'])
    op.execute("CREATE UNIQUE INDEX uq_user_account_email_lower ON user_account (lower(email))")


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP INDEX uq_user_account_email_lower")
    op.drop_constraint('uq_user_account_username', 'user_account', type_='unique')
