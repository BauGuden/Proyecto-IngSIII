from database.conexion import db
from models import Devolucion, Equipo, Prestamo
from services import ReglaNegocio


class DevolucionService:
    """CL-07 | RF4 | CU-04 | MC-02 | RN-07 a RN-10 | RN-12"""

    @staticmethod
    def registrar_devolucion(
        prestamo_id,
        fecha_devolucion,
        condicion_equipo,
        observaciones=None,
    ):
        """Guarda la devolución, finaliza el préstamo y actualiza el equipo."""
        with db.session.begin():
            prestamo = db.session.get(
                Prestamo, prestamo_id, with_for_update=True
            )
            if prestamo is None:
                raise ReglaNegocio("El préstamo seleccionado no existe.")
            if prestamo.devolucion is not None:
                raise ReglaNegocio(
                    "Este préstamo ya tiene una devolución registrada."
                )
            if prestamo.estado != Prestamo.ACTIVO:
                raise ReglaNegocio(
                    "Solo se pueden devolver préstamos activos."
                )
            if fecha_devolucion < prestamo.fecha_prestamo:
                raise ReglaNegocio(
                    "La devolución no puede ser anterior al préstamo."
                )
            if condicion_equipo not in Devolucion.CONDICIONES:
                raise ReglaNegocio(
                    "Selecciona una condición válida para el equipo."
                )

            equipo = db.session.get(
                Equipo, prestamo.equipo_id, with_for_update=True
            )
            devolucion = Devolucion(
                prestamo_id=prestamo.id,
                fecha_devolucion=fecha_devolucion,
                condicion_equipo=condicion_equipo,
                observaciones=observaciones,
            )
            db.session.add(devolucion)
            if condicion_equipo == Devolucion.BUENO:
                equipo.estado = Equipo.DISPONIBLE
            else:
                equipo.estado = Equipo.MANTENIMIENTO
            prestamo.estado = Prestamo.FINALIZADO
            db.session.flush()
            return devolucion.id
