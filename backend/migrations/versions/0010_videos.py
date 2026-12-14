"""Videoteca privada por paciente. Los archivos no forman parte del respaldo clínico."""
from alembic import op

revision = "0010"
down_revision = "0009"


def upgrade():
    op.execute("""
        CREATE TABLE video_paciente (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            paciente_id uuid NOT NULL REFERENCES paciente(id),
            autor_id uuid NOT NULL REFERENCES fisioterapeuta(id),
            referencia varchar(64) NOT NULL,
            movimiento_id uuid NOT NULL REFERENCES movimiento(id),
            lado char(1) NOT NULL CHECK(lado IN ('D','I')),
            formato text NOT NULL CHECK(formato IN ('video/mp4','video/webm')),
            duracion_ms integer NOT NULL CHECK(duracion_ms>0),
            creado_en timestamptz NOT NULL DEFAULT now(),
            eliminado_en timestamptz,
            eliminado_por_id uuid REFERENCES fisioterapeuta(id)
        );
        CREATE INDEX ix_video_paciente ON video_paciente(paciente_id,creado_en);
        CREATE TABLE archivo_video (
            video_id uuid PRIMARY KEY REFERENCES video_paciente(id) ON DELETE CASCADE,
            contenido bytea NOT NULL CHECK(octet_length(contenido) BETWEEN 1 AND 41943040)
        );
        ALTER TABLE intento ADD COLUMN video_id uuid REFERENCES video_paciente(id);
        CREATE INDEX ix_intento_video ON intento(video_id) WHERE video_id IS NOT NULL;
    """)


def downgrade():
    op.drop_column("intento","video_id")
    op.drop_table("archivo_video")
    op.drop_table("video_paciente")
