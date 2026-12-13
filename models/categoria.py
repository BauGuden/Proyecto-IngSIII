from database.conexion import db


class Categoria(db.Model):
    """CL-01 | RF1 | CU-01 | CU-05"""

    __tablename__ = "categorias"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), nullable=False, unique=True)
    descripcion = db.Column(db.String(500))
    equipos = db.relationship(
        "Equipo", back_populates="categoria", passive_deletes="all"
    )

    __table_args__ = (
        db.CheckConstraint("btrim(nombre) <> ''", name="ck_categoria_nombre"),
    )
