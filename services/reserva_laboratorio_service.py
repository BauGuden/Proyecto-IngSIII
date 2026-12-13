from datetime import timedelta

from config.fechas import ahora_local
from database.conexion import db
from models import Laboratorio, ReservaLaboratorio, Usuario
from services import ReglaNegocio
from services.horarios import HORAS_MAXIMAS_AULA, HORAS_MINIMAS_AULA


class ReservaLaboratorioService:
    """CL-10 | RF5 | CU-08 | Reglas de la agenda de aulas."""

    @staticmethod
    def reservar(laboratorio_id, usuario_id, inicio, fin, motivo):
        with db.session.begin():
            usuario = db.session.get(Usuario, usuario_id, with_for_update=True)
            if usuario is None or not usuario.activo:
                raise ReglaNegocio(
                    "Selecciona un usuario registrado y activo."
                )
            # Serializa las comprobaciones para un mismo laboratorio.
            laboratorio = db.session.get(
                Laboratorio, laboratorio_id, with_for_update=True
            )
            if laboratorio is None:
                raise ReglaNegocio("El laboratorio seleccionado no existe.")

            ahora = ahora_local().replace(second=0, microsecond=0)
            if inicio < ahora:
                raise ReglaNegocio(
                    "El inicio de la reserva debe ser desde la hora actual."
                )
            if fin <= inicio:
                raise ReglaNegocio(
                    "La hora de fin debe ser posterior al inicio."
                )
            if inicio.date() != fin.date():
                raise ReglaNegocio(
                    "La reserva debe comenzar y terminar el mismo día."
                )

            duracion = fin - inicio
            if not (
                timedelta(hours=HORAS_MINIMAS_AULA)
                <= duracion
                <= timedelta(hours=HORAS_MAXIMAS_AULA)
            ):
                raise ReglaNegocio(
                    f"La reserva debe durar entre {HORAS_MINIMAS_AULA} "
                    f"y {HORAS_MAXIMAS_AULA} horas."
                )

            conflicto = db.session.scalar(
                db.select(ReservaLaboratorio.id)
                .filter_by(laboratorio_id=laboratorio.id, cancelada=False)
                .where(
                    ReservaLaboratorio.inicio < fin,
                    ReservaLaboratorio.fin > inicio,
                )
                .limit(1)
            )
            if conflicto is not None:
                raise ReglaNegocio(
                    "El laboratorio ya está reservado en ese horario."
                )

            db.session.add(
                ReservaLaboratorio(
                    laboratorio_id=laboratorio.id,
                    usuario_id=usuario.id,
                    inicio=inicio,
                    fin=fin,
                    motivo=motivo,
                )
            )

    @staticmethod
    def cancelar(reserva_id):
        with db.session.begin():
            reserva = db.session.get(
                ReservaLaboratorio, reserva_id, with_for_update=True
            )
            if reserva is None or reserva.cancelada:
                raise ReglaNegocio(
                    "La reserva ya no está disponible para cancelar."
                )
            if reserva.inicio <= ahora_local():
                raise ReglaNegocio(
                    "Solo se pueden cancelar reservas antes del inicio."
                )
            reserva.cancelada = True
