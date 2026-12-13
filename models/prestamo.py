from database.conexion import db


class Prestamo(db.Model):
    """CL-04 | RF3 | RF4 | CU-03 | CU-04 | CU-06 | RN-05 | RN-06"""

    __tablename__ = "prestamos"

    ACTIVO = "ACTIVO"
    FINALIZADO = "FINALIZADO"

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    equipo_id = db.Column(
        db.Integer,
        db.ForeignKey("equipos.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    fecha_prestamo = db.Column(db.DateTime, nullable=False)
    fecha_devolucion_prevista = db.Column(db.DateTime, nullable=False)
    estado = db.Column(db.String(10), nullable=False, default=ACTIVO)
    observaciones = db.Column(db.String(500))

    usuario = db.relationship("Usuario", back_populates="prestamos")
    equipo = db.relationship("Equipo", back_populates="prestamos")
    devolucion = db.relationship(
        "Devolucion",
        back_populates="prestamo",
        uselist=False,
        passive_deletes="all",
    )

    __table_args__ = (
        db.CheckConstraint(
            "estado IN ('ACTIVO', 'FINALIZADO')",
            name="ck_prestamo_estado",
        ),
        db.CheckConstraint(
            "fecha_devolucion_prevista > fecha_prestamo",
            name="ck_prestamo_fechas",
        ),
        db.Index(
            "ux_prestamo_equipo_activo",
            equipo_id,
            unique=True,
            postgresql_where=(estado == ACTIVO),
        ),
    )

    def esta_vencido(self, ahora):
        return (
            self.estado == self.ACTIVO
            and self.fecha_devolucion_prevista < ahora
        )
