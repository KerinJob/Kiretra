"""Mediciones agrupadas por repetición y trazabilidad de cada análisis."""
from alembic import op

revision = "0009"
down_revision = "0008"


def upgrade() -> None:
    op.execute("""
        ALTER TABLE autorizacion_captura ADD COLUMN repeticion integer NOT NULL DEFAULT 1
            CHECK (repeticion > 0);
        CREATE TABLE medicion (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            evaluacion_id uuid NOT NULL REFERENCES evaluacion(id),
            movimiento_id uuid NOT NULL REFERENCES movimiento(id),
            lado char(1) NOT NULL CHECK (lado IN ('D','I')),
            repeticion integer NOT NULL CHECK (repeticion > 0),
            UNIQUE(evaluacion_id, movimiento_id, lado, repeticion)
        );
        CREATE TABLE intento (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            medicion_id uuid NOT NULL REFERENCES medicion(id) ON DELETE CASCADE,
            autorizacion_id uuid NOT NULL REFERENCES autorizacion_captura(id),
            numero integer NOT NULL CHECK (numero > 0),
            motivo text,
            creado_en timestamptz NOT NULL DEFAULT now(),
            estado text NOT NULL CHECK (estado IN ('pendiente','revisable','fallido','descartado','confirmado')),
            incidencias jsonb NOT NULL DEFAULT '{}',
            modelo text NOT NULL, algoritmo text NOT NULL, protocolo text NOT NULL,
            formato text NOT NULL, giro integer NOT NULL, espejo boolean NOT NULL,
            duracion_ms integer, fotogramas integer, validos integer,
            cuadro integer, tiempo_ms integer, angulo double precision,
            confirmado_por_id uuid REFERENCES fisioterapeuta(id), confirmado_en timestamptz,
            UNIQUE(medicion_id, numero),
            CHECK (numero=1 OR (motivo IS NOT NULL AND btrim(motivo)<>'')),
            CHECK (estado<>'fallido' OR incidencias<>'{}'::jsonb),
            CHECK (CASE WHEN estado='confirmado' THEN
                num_nulls(cuadro,tiempo_ms,angulo,confirmado_por_id,confirmado_en,fotogramas,validos,duracion_ms)=0
                AND angulo BETWEEN 0 AND 180 AND cuadro>=0 AND cuadro<fotogramas
                AND validos>0 AND tiempo_ms>=0 AND tiempo_ms<duracion_ms
                ELSE num_nonnulls(cuadro,tiempo_ms,angulo,confirmado_por_id,confirmado_en)=0 END)
        );
        CREATE UNIQUE INDEX ux_confirmado ON intento(medicion_id) WHERE estado='confirmado';
        CREATE INDEX ix_intento_autorizacion ON intento(autorizacion_id);
    """)


def downgrade() -> None:
    op.drop_table("intento")
    op.drop_table("medicion")
    op.drop_column("autorizacion_captura", "repeticion")
