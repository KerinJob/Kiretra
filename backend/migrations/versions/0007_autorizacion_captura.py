"""Constancia de consentimiento documentado antes de habilitar la captura."""
from alembic import op

revision = "0007"
down_revision = "0006"


def upgrade() -> None:
    op.execute("""
        CREATE TABLE autorizacion_captura (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            evaluacion_id uuid NOT NULL REFERENCES evaluacion(id),
            acceso_id uuid NOT NULL REFERENCES acceso(id),
            movimiento_id uuid NOT NULL REFERENCES movimiento(id),
            lado char(1) NOT NULL CHECK (lado IN ('D','I')),
            referencia varchar(64) NOT NULL CHECK (btrim(referencia) <> ''),
            version_sesion integer NOT NULL,
            creado_en timestamptz NOT NULL DEFAULT now(),
            expira timestamptz NOT NULL DEFAULT now() + interval '15 minutes'
        )
    """)
    op.create_index("ix_captura_evaluacion", "autorizacion_captura", ["evaluacion_id"])


def downgrade() -> None:
    op.drop_table("autorizacion_captura")
