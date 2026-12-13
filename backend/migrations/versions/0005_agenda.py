"""Agenda compartida y apertura de sesiones."""
from alembic import op

revision = "0005"
down_revision = "0004"


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    op.execute("""
        CREATE TABLE cita (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            paciente_id uuid NOT NULL REFERENCES paciente(id),
            programado_id uuid NOT NULL REFERENCES fisioterapeuta(id),
            inicio timestamptz NOT NULL,
            fin timestamptz NOT NULL CHECK (fin > inicio),
            estado text NOT NULL DEFAULT 'programada' CHECK (estado IN
                ('programada','cancelada','inasistencia','en_atencion','completada')),
            motivo varchar(250),
            version integer NOT NULL DEFAULT 1,
            creado_en timestamptz NOT NULL DEFAULT now(),
            UNIQUE (id, paciente_id),
            CONSTRAINT turno_profesional EXCLUDE USING gist
                (programado_id WITH =, tstzrange(inicio,fin,'[)') WITH &&)
                WHERE (estado IN ('programada','en_atencion')),
            CONSTRAINT turno_paciente EXCLUDE USING gist
                (paciente_id WITH =, tstzrange(inicio,fin,'[)') WITH &&)
                WHERE (estado IN ('programada','en_atencion'))
        )
    """)
    op.create_index("ix_cita_inicio", "cita", ["inicio"])
    op.execute("""
        CREATE TABLE sesion (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            paciente_id uuid NOT NULL REFERENCES paciente(id),
            cita_id uuid UNIQUE,
            responsable_id uuid NOT NULL REFERENCES fisioterapeuta(id),
            atendio_id uuid NOT NULL REFERENCES fisioterapeuta(id),
            inicio timestamptz NOT NULL DEFAULT now(),
            fin timestamptz CHECK (fin >= inicio),
            motivo_sustitucion varchar(250),
            creado_en timestamptz NOT NULL DEFAULT now(),
            FOREIGN KEY (cita_id, paciente_id) REFERENCES cita(id, paciente_id)
        )
    """)
    op.create_index("ix_sesion_inicio", "sesion", ["inicio"])
    for column in ("paciente_id", "atendio_id"):
        op.execute(f"CREATE UNIQUE INDEX abierta_{column} ON sesion({column}) WHERE fin IS NULL")


def downgrade() -> None:
    op.drop_table("sesion")
    op.drop_table("cita")
