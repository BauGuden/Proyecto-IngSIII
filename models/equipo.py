from config.fechas import ahora_local
from database.conexion import db


class Equipo(db.Model):
    """CL-02 | RF1 | RF3 | RF4 | CU-01 | CU-03 | CU-04 | CU-05 | RN-01"""

    __tablename__ = "equipos"

    DISPONIBLE = "DISPONIBLE"
    PRESTADO = "PRESTADO"
    MANTENIMIENTO = "MANTENIMIENTO"
    ESTADOS = (DISPONIBLE, PRESTADO, MANTENIMIENTO)
    ESTADOS_MANUALES = (DISPONIBLE, MANTENIMIENTO)

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(40), nullable=False, unique=True)
    nombre = db.Column(db.String(120), nullable=False)
    descripcion = db.Column(db.String(500))
    marca = db.Column(db.String(80), nullable=False)
    modelo = db.Column(db.String(80), nullable=False)
    categoria_id = db.Column(
        db.Integer,
        db.ForeignKey("categorias.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    estado = db.Column(db.String(16), nullable=False, default=DISPONIBLE)
    fecha_registro = db.Column(
        db.DateTime, nullable=False, default=ahora_local
    )

    categoria = db.relationship("Categoria", back_populates="equipos")
    prestamos = db.relationship(
        "Prestamo", back_populates="equipo", passive_deletes="all"
    )

    __table_args__ = (
        db.CheckConstraint(
            "estado IN ('DISPONIBLE', 'PRESTADO', 'MANTENIMIENTO')",
            name="ck_equipo_estado",
        ),
        db.CheckConstraint("btrim(codigo) <> ''", name="ck_equipo_codigo"),
        db.CheckConstraint("btrim(nombre) <> ''", name="ck_equipo_nombre"),
    )
