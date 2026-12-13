"""Cuentas individuales y sesiones revocables."""
from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    op.execute("""
        CREATE TABLE fisioterapeuta (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            usuario varchar(48) UNIQUE NOT NULL CHECK (usuario = lower(usuario)),
            nombre varchar(120) NOT NULL,
            password_hash text NOT NULL,
            activo boolean NOT NULL DEFAULT true,
            creado_en timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE TABLE acceso (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            fisioterapeuta_id uuid NOT NULL REFERENCES fisioterapeuta(id) ON DELETE CASCADE,
            token_hash char(64) UNIQUE NOT NULL,
            creado_en timestamptz NOT NULL DEFAULT now(),
            expira timestamptz NOT NULL,
            revocado boolean NOT NULL DEFAULT false
        )
    """)
    op.create_index("ix_acceso_profesional", "acceso", ["fisioterapeuta_id"])


def downgrade() -> None:
    op.drop_table("acceso")
    op.drop_table("fisioterapeuta")
