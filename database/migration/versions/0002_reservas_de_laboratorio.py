"""Incorpora aulas de computación y su agenda de reservas."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "laboratorios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("codigo", sa.String(40), nullable=False),
        sa.Column("nombre", sa.String(120), nullable=False),
        sa.Column("ubicacion", sa.String(120), nullable=False),
        sa.Column("computadoras", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "computadoras > 0", name="ck_laboratorio_computadoras"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("codigo"),
    )
    op.create_table(
        "reservas_laboratorio",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("laboratorio_id", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column("inicio", sa.DateTime(), nullable=False),
        sa.Column("fin", sa.DateTime(), nullable=False),
        sa.Column("motivo", sa.String(200), nullable=False),
        sa.Column("cancelada", sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "CAST(inicio AS DATE) = CAST(fin AS DATE)",
            name="ck_reserva_mismo_dia",
        ),
        sa.CheckConstraint(
            "fin - inicio BETWEEN INTERVAL '2 hours' AND INTERVAL '4 hours'",
            name="ck_reserva_duracion",
        ),
        sa.CheckConstraint("btrim(motivo) <> ''", name="ck_reserva_motivo"),
        sa.ForeignKeyConstraint(
            ["laboratorio_id"], ["laboratorios.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["usuario_id"], ["usuarios.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_reserva_laboratorio_inicio",
        "reservas_laboratorio",
        ["laboratorio_id", "inicio"],
    )
    op.create_index(
        op.f("ix_reservas_laboratorio_usuario_id"),
        "reservas_laboratorio",
        ["usuario_id"],
    )


def downgrade():
    op.drop_table("reservas_laboratorio")
    op.drop_table("laboratorios")
