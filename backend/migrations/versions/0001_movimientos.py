"""Catálogo inicial de movimientos autorizados."""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None


def upgrade() -> None:
    table = op.create_table(
        "movimiento",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("codigo", sa.String(40), nullable=False, unique=True),
        sa.Column("articulacion", sa.String(32), nullable=False),
        sa.Column("nombre", sa.String(80), nullable=False),
        sa.Column("plano", sa.String(32), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.bulk_insert(table, [
        dict(codigo="flexion_codo", articulacion="Codo", nombre="Flexión de codo", plano="Sagital"),
        dict(codigo="abduccion_hombro", articulacion="Hombro", nombre="Abducción de hombro", plano="Frontal"),
    ])


def downgrade() -> None:
    op.drop_table("movimiento")
