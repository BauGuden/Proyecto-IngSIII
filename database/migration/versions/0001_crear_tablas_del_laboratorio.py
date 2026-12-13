"""Crea las cinco tablas de aplicación del laboratorio."""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "categorias",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=80), nullable=False),
        sa.Column("descripcion", sa.String(length=500), nullable=True),
        sa.CheckConstraint("btrim(nombre) <> ''", name="ck_categoria_nombre"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nombre"),
    )
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ci", sa.String(length=30), nullable=False),
        sa.Column("nombres", sa.String(length=80), nullable=False),
        sa.Column("apellidos", sa.String(length=80), nullable=False),
        sa.Column("correo", sa.String(length=254), nullable=False),
        sa.Column("matricula", sa.String(length=30), nullable=True),
        sa.Column("tipo_usuario", sa.String(length=16), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False),
        sa.Column("fecha_registro", sa.DateTime(), nullable=False),
        sa.CheckConstraint("btrim(ci) <> ''", name="ck_usuario_ci"),
        sa.CheckConstraint(
            "tipo_usuario IN ('ESTUDIANTE', 'DOCENTE', 'ADMINISTRATIVO')",
            name="ck_usuario_tipo",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("ci"),
    )
    op.create_table(
        "equipos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("codigo", sa.String(length=40), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.Column("descripcion", sa.String(length=500), nullable=True),
        sa.Column("marca", sa.String(length=80), nullable=False),
        sa.Column("modelo", sa.String(length=80), nullable=False),
        sa.Column("categoria_id", sa.Integer(), nullable=False),
        sa.Column("estado", sa.String(length=16), nullable=False),
        sa.Column("fecha_registro", sa.DateTime(), nullable=False),
        sa.CheckConstraint("btrim(codigo) <> ''", name="ck_equipo_codigo"),
        sa.CheckConstraint("btrim(nombre) <> ''", name="ck_equipo_nombre"),
        sa.CheckConstraint(
            "estado IN ('DISPONIBLE', 'PRESTADO', 'MANTENIMIENTO')",
            name="ck_equipo_estado",
        ),
        sa.ForeignKeyConstraint(
            ["categoria_id"], ["categorias.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("codigo"),
    )
    op.create_index(
        op.f("ix_equipos_categoria_id"),
        "equipos",
        ["categoria_id"],
        unique=False,
    )
    op.create_table(
        "prestamos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column("equipo_id", sa.Integer(), nullable=False),
        sa.Column("fecha_prestamo", sa.DateTime(), nullable=False),
        sa.Column("fecha_devolucion_prevista", sa.DateTime(), nullable=False),
        sa.Column("estado", sa.String(length=10), nullable=False),
        sa.Column("observaciones", sa.String(length=500), nullable=True),
        sa.CheckConstraint(
            "estado IN ('ACTIVO', 'FINALIZADO')", name="ck_prestamo_estado"
        ),
        sa.CheckConstraint(
            "fecha_devolucion_prevista > fecha_prestamo",
            name="ck_prestamo_fechas",
        ),
        sa.ForeignKeyConstraint(
            ["equipo_id"], ["equipos.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["usuario_id"], ["usuarios.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_prestamos_equipo_id"),
        "prestamos",
        ["equipo_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_prestamos_usuario_id"),
        "prestamos",
        ["usuario_id"],
        unique=False,
    )
    op.create_index(
        "ux_prestamo_equipo_activo",
        "prestamos",
        ["equipo_id"],
        unique=True,
        postgresql_where=sa.text("estado = 'ACTIVO'"),
    )
    op.create_table(
        "devoluciones",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("prestamo_id", sa.Integer(), nullable=False),
        sa.Column("fecha_devolucion", sa.DateTime(), nullable=False),
        sa.Column("condicion_equipo", sa.String(length=6), nullable=False),
        sa.Column("observaciones", sa.String(length=500), nullable=True),
        sa.CheckConstraint(
            "condicion_equipo IN ('BUENO', 'DANADO')",
            name="ck_devolucion_condicion",
        ),
        sa.ForeignKeyConstraint(
            ["prestamo_id"], ["prestamos.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("prestamo_id"),
    )


def downgrade():
    op.drop_table("devoluciones")
    op.drop_table("prestamos")
    op.drop_table("equipos")
    op.drop_table("usuarios")
    op.drop_table("categorias")
