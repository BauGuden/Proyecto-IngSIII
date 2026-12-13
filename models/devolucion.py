from database.conexion import db


class Devolucion(db.Model):
    """CL-05 | RF4 | CU-04 | CU-06 | RN-08"""

    __tablename__ = "devoluciones"

    BUENO = "BUENO"
    DANADO = "DANADO"
    CONDICIONES = (BUENO, DANADO)

    id = db.Column(db.Integer, primary_key=True)
    prestamo_id = db.Column(
        db.Integer,
        db.ForeignKey("prestamos.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
    )
    fecha_devolucion = db.Column(db.DateTime, nullable=False)
    condicion_equipo = db.Column(db.String(6), nullable=False)
    observaciones = db.Column(db.String(500))

    prestamo = db.relationship("Prestamo", back_populates="devolucion")

    __table_args__ = (
        db.CheckConstraint(
            "condicion_equipo IN ('BUENO', 'DANADO')",
            name="ck_devolucion_condicion",
        ),
    )
