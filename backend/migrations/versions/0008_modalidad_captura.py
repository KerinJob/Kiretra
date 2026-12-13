"""Vincular el modo de visualización a la autorización de captura."""
from alembic import op

revision = "0008"
down_revision = "0007"


def upgrade() -> None:
    op.execute("""
        ALTER TABLE autorizacion_captura ADD COLUMN modalidad text
        NOT NULL DEFAULT 'resumen' CHECK (modalidad IN ('resumen','habitual','piloto'))
    """)


def downgrade() -> None:
    op.drop_column("autorizacion_captura", "modalidad")
