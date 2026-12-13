from database.conexion import db


class ReservaLaboratorio(db.Model):
    """CL-09 | RF5 | CU-08 | Franja asignada a un usuario en un aula."""

    __tablename__ = "reservas_laboratorio"

    id = db.Column(db.Integer, primary_key=True)
    laboratorio_id = db.Column(
        db.Integer,
        db.ForeignKey("laboratorios.id", ondelete="RESTRICT"),
        nullable=False,
    )
    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    inicio = db.Column(db.DateTime, nullable=False)
    fin = db.Column(db.DateTime, nullable=False)
    motivo = db.Column(db.String(200), nullable=False)
    cancelada = db.Column(db.Boolean, nullable=False, default=False)

    laboratorio = db.relationship("Laboratorio")
    usuario = db.relationship("Usuario")

    __table_args__ = (
        db.CheckConstraint(
            "CAST(inicio AS DATE) = CAST(fin AS DATE)",
            name="ck_reserva_mismo_dia",
        ),
        db.CheckConstraint(
            "fin - inicio BETWEEN INTERVAL '2 hours' AND INTERVAL '4 hours'",
            name="ck_reserva_duracion",
        ),
        db.CheckConstraint("btrim(motivo) <> ''", name="ck_reserva_motivo"),
        db.Index("ix_reserva_laboratorio_inicio", laboratorio_id, inicio),
    )

    def estado_en(self, ahora):
        if self.cancelada:
            return "CANCELADA"
        if self.fin <= ahora:
            return "FINALIZADA"
        if self.inicio <= ahora:
            return "EN_USO"
        return "PROGRAMADA"
