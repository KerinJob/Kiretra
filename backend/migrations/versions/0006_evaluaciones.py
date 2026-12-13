"""Observaciones y evaluaciones por sesión."""
from alembic import op

revision = "0006"
down_revision = "0005"


def upgrade() -> None:
    op.execute("""
        ALTER TABLE sesion
          ADD COLUMN observaciones varchar(4000),
          ADD COLUMN anotado_por_id uuid REFERENCES fisioterapeuta(id),
          ADD COLUMN anotado_en timestamptz,
          ADD COLUMN version integer NOT NULL DEFAULT 1
    """)
    op.create_index("ix_sesion_paciente_inicio", "sesion", ["paciente_id", "inicio"])
    op.execute("""
        CREATE TABLE evaluacion (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            sesion_id uuid NOT NULL REFERENCES sesion(id),
            fecha timestamptz NOT NULL DEFAULT now(),
            motivo varchar(500) NOT NULL CHECK (btrim(motivo) <> ''),
            antecedentes varchar(2000),
            diagnostico_profesional varchar(2000),
            observaciones varchar(4000),
            creado_por_id uuid NOT NULL REFERENCES fisioterapeuta(id),
            actualizado_por_id uuid NOT NULL REFERENCES fisioterapeuta(id),
            actualizado_en timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.create_index("ix_evaluacion_sesion_fecha", "evaluacion", ["sesion_id", "fecha"])


def downgrade() -> None:
    op.drop_table("evaluacion")
    op.drop_index("ix_sesion_paciente_inicio", table_name="sesion")
    op.execute("""
        ALTER TABLE sesion DROP COLUMN version, DROP COLUMN anotado_en,
            DROP COLUMN anotado_por_id, DROP COLUMN observaciones
    """)
