"""Fichas compartidas. El código permanece estable al reasignar o inactivar."""
from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade() -> None:
    op.execute("CREATE SEQUENCE paciente_codigo_seq START 100001")
    op.execute("""
        CREATE TABLE paciente (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            codigo text NOT NULL UNIQUE DEFAULT ('K-' || nextval('paciente_codigo_seq')::text),
            nombres varchar(90) NOT NULL CHECK (btrim(nombres) <> ''),
            apellidos varchar(90) NOT NULL CHECK (btrim(apellidos) <> ''),
            nombre_busqueda text NOT NULL,
            nacimiento date,
            documento varchar(32),
            documento_normalizado varchar(32) UNIQUE,
            telefono varchar(30),
            responsable_id uuid NOT NULL REFERENCES fisioterapeuta(id),
            activo boolean NOT NULL DEFAULT true,
            version integer NOT NULL DEFAULT 1,
            creado_en timestamptz NOT NULL DEFAULT now(),
            actualizado_en timestamptz NOT NULL DEFAULT now(),
            CHECK ((documento IS NULL) = (documento_normalizado IS NULL))
        )
    """)
    op.execute("ALTER SEQUENCE paciente_codigo_seq OWNED BY paciente.codigo")
    op.create_index("ix_paciente_responsable", "paciente", ["responsable_id", "activo"])
    op.create_index("ix_paciente_nombre", "paciente", ["nombre_busqueda"])


def downgrade() -> None:
    op.drop_table("paciente")
