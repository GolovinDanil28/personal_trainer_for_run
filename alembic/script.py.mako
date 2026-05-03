"""Шаблон миграции Alembic."""
from alembic import op
import sqlalchemy as sa


def upgrade() -> None:
    """Применить миграцию."""
    pass


def downgrade() -> None:
    """Отменить миграцию."""
    pass
