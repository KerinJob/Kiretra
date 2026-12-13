"""Resumen clínico opcional de la ficha general."""
from alembic import op
import sqlalchemy as sa

revision = "0004"
down_revision = "0003"


def upgrade() -> None:
    op.add_column("paciente", sa.Column("antecedentes", sa.String(2000)))


def downgrade() -> None:
    op.drop_column("paciente", "antecedentes")
