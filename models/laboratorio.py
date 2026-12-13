from database.conexion import db


class Laboratorio(db.Model):
    """CL-08 | RF5 | CU-07 | Aula con computadoras para reservar."""

    __tablename__ = "laboratorios"

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(40), nullable=False, unique=True)
    nombre = db.Column(db.String(120), nullable=False)
    ubicacion = db.Column(db.String(120), nullable=False)
    computadoras = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        db.CheckConstraint(
            "computadoras > 0", name="ck_laboratorio_computadoras"
        ),
    )
