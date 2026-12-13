from config.fechas import ahora_local
from database.conexion import db
from models import Equipo, Prestamo, Usuario
from services import ReglaNegocio
from services.horarios import HORAS_MAXIMAS_EQUIPO, plazo_calendario_equipo


class PrestamoService:
    """CL-06 | RF3 | CU-03 | MC-01 | RN-03 a RN-06 | RN-13 a RN-15"""

    @staticmethod
    def registrar_prestamo(
        usuario_id,
        equipo_id,
        fecha_prestamo,
        fecha_devolucion_prevista,
        observaciones=None,
        *,
        reloj=ahora_local,
    ):
        """Registra el préstamo y actualiza el equipo en una transacción."""
        with db.session.begin():
            # Los bloqueos coordinan estas validaciones con las ediciones.
            usuario = db.session.get(Usuario, usuario_id, with_for_update=True)
            if usuario is None:
                raise ReglaNegocio("El usuario seleccionado no existe.")
            if not usuario.activo:
                raise ReglaNegocio("El usuario está inactivo.")

            equipo = db.session.get(Equipo, equipo_id, with_for_update=True)
            if equipo is None:
                raise ReglaNegocio("El equipo seleccionado no existe.")
            if equipo.estado != Equipo.DISPONIBLE:
                raise ReglaNegocio(
                    "El equipo seleccionado no está disponible."
                )

            activo = db.session.scalar(
                db.select(Prestamo.id).filter_by(
                    equipo_id=equipo.id, estado=Prestamo.ACTIVO
                )
            )
            if activo is not None:
                raise ReglaNegocio("El equipo ya tiene un préstamo activo.")
            if fecha_prestamo.date() < reloj().date():
                raise ReglaNegocio(
                    "La fecha del préstamo debe ser hoy o posterior."
                )
            if fecha_devolucion_prevista <= fecha_prestamo:
                raise ReglaNegocio(
                    "La fecha prevista debe ser posterior al préstamo."
                )
            if (
                fecha_prestamo.weekday() >= 5
                or fecha_devolucion_prevista.weekday() >= 5
            ):
                raise ReglaNegocio(
                    "La entrega y la devolución prevista "
                    "deben ser de lunes a viernes."
                )
            if (
                fecha_devolucion_prevista - fecha_prestamo
                > plazo_calendario_equipo(fecha_prestamo)
            ):
                raise ReglaNegocio(
                    "El plazo máximo es de "
                    f"{HORAS_MAXIMAS_EQUIPO} horas hábiles."
                )

            prestamo = Prestamo(
                usuario_id=usuario.id,
                equipo_id=equipo.id,
                fecha_prestamo=fecha_prestamo,
                fecha_devolucion_prevista=fecha_devolucion_prevista,
                estado=Prestamo.ACTIVO,
                observaciones=observaciones,
            )
            db.session.add(prestamo)
            equipo.estado = Equipo.PRESTADO
            db.session.flush()
            return prestamo.id
