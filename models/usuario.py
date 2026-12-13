from config.fechas import ahora_local
from database.conexion import db


class Usuario(db.Model):
    """CL-03 | RF2 | RF3 | CU-02 | CU-03 | CU-06 | RN-02"""

    __tablename__ = "usuarios"

    TIPOS = ("ESTUDIANTE", "DOCENTE", "ADMINISTRATIVO")

    id = db.Column(db.Integer, primary_key=True)
    ci = db.Column(db.String(30), nullable=False, unique=True)
    nombres = db.Column(db.String(80), nullable=False)
    apellidos = db.Column(db.String(80), nullable=False)
    correo = db.Column(db.String(254), nullable=False)
    matricula = db.Column(db.String(30))
    tipo_usuario = db.Column(db.String(16), nullable=False)
    activo = db.Column(db.Boolean, nullable=False, default=True)
    fecha_registro = db.Column(
        db.DateTime, nullable=False, default=ahora_local
    )

    prestamos = db.relationship(
        "Prestamo", back_populates="usuario", passive_deletes="all"
    )

    __table_args__ = (
        db.CheckConstraint(
            "tipo_usuario IN ('ESTUDIANTE', 'DOCENTE', 'ADMINISTRATIVO')",
            name="ck_usuario_tipo",
        ),
        db.CheckConstraint("btrim(ci) <> ''", name="ck_usuario_ci"),
    )

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"
