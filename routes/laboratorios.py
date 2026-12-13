from datetime import date, datetime, time, timedelta

from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import cast
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from config.fechas import ahora_local
from database.conexion import db
from models import Laboratorio, ReservaLaboratorio, Usuario
from routes.formularios import Formulario
from services import ReglaNegocio
from services.horarios import HORAS_MAXIMAS_AULA, HORAS_MINIMAS_AULA
from services.reserva_laboratorio_service import ReservaLaboratorioService

bp = Blueprint("laboratorios", __name__, url_prefix="/laboratorios")


@bp.get("/")
def listar():
    consulta = db.select(Laboratorio).order_by(Laboratorio.codigo)
    return render_template(
        "laboratorios/lista.html",
        pagina=db.paginate(consulta, per_page=12, error_out=False),
    )


@bp.route("/nuevo", methods=["GET", "POST"])
@bp.route("/<int:laboratorio_id>/editar", methods=["GET", "POST"])
def guardar(laboratorio_id=None):
    """RF5 | CU-07: alta y edición de aulas."""
    laboratorio = (
        db.get_or_404(Laboratorio, laboratorio_id)
        if laboratorio_id is not None
        else None
    )
    formulario = Formulario(vars(laboratorio) if laboratorio else None)
    if request.method == "POST":
        datos = {
            "codigo": formulario.codigo("codigo", 40),
            "nombre": formulario.texto("nombre", 120),
            "ubicacion": formulario.texto("ubicacion", 120),
            "computadoras": formulario.entero_positivo("computadoras"),
        }
        if not formulario.errores:
            try:
                if laboratorio is None:
                    db.session.add(Laboratorio(**datos))
                else:
                    for campo, valor in datos.items():
                        setattr(laboratorio, campo, valor)
                db.session.commit()
            except IntegrityError as error:
                db.session.rollback()
                if (
                    error.orig.diag.constraint_name
                    != "laboratorios_codigo_key"
                ):
                    raise
                formulario.errores["codigo"] = (
                    "Ya existe un laboratorio con ese código."
                )
            else:
                flash("Laboratorio guardado correctamente.", "success")
                return redirect(url_for("laboratorios.listar"))

    return render_template(
        "laboratorios/formulario.html",
        laboratorio=laboratorio,
        formulario=formulario,
    ), 422 if formulario.errores else 200


@bp.get("/reservas/")
def agenda():
    """RF5 | CU-08: permite consultar reservas por laboratorio y día."""
    ahora = ahora_local()
    laboratorio_id = request.args.get("laboratorio_id", type=int)
    dia = request.args.get("dia", type=date.fromisoformat)
    historial = request.args.get("vista") == "historial"
    consulta = db.select(ReservaLaboratorio).options(
        joinedload(ReservaLaboratorio.laboratorio),
        joinedload(ReservaLaboratorio.usuario),
    )
    if not historial and dia is None:
        consulta = consulta.where(
            ReservaLaboratorio.fin > ahora,
            ReservaLaboratorio.cancelada.is_(False),
        )
    if laboratorio_id is not None:
        consulta = consulta.where(
            ReservaLaboratorio.laboratorio_id == laboratorio_id
        )
    if dia is not None:
        consulta = consulta.where(
            cast(ReservaLaboratorio.inicio, db.Date) == dia
        )

    orden = (
        ReservaLaboratorio.inicio.desc()
        if historial
        else ReservaLaboratorio.inicio
    )
    laboratorios = db.session.scalars(
        db.select(Laboratorio).order_by(Laboratorio.codigo)
    ).all()
    return render_template(
        "laboratorios/agenda.html",
        pagina=db.paginate(
            consulta.order_by(orden, ReservaLaboratorio.id),
            per_page=12,
            error_out=False,
        ),
        ahora=ahora,
        laboratorio_id=laboratorio_id,
        dia=dia.isoformat() if dia else "",
        historial=historial,
        laboratorios=laboratorios,
    )


@bp.route("/reservas/nueva", methods=["GET", "POST"])
def reservar():
    """RF5 | CU-08: registra una reserva de aula."""
    ahora = ahora_local().replace(second=0, microsecond=0)
    dia = request.args.get("dia", type=date.fromisoformat)
    duracion = timedelta(hours=HORAS_MINIMAS_AULA)
    inicio = ahora + timedelta(minutes=30 - ahora.minute % 30)
    if dia and dia > ahora.date():
        inicio = datetime.combine(dia, time(8))
    elif (inicio + duracion).date() != ahora.date():
        inicio = datetime.combine(ahora.date() + timedelta(days=1), time(8))
    formulario = Formulario(
        {
            "laboratorio_id": request.args.get("laboratorio_id", type=int),
            "inicio": inicio.isoformat(timespec="minutes"),
            "fin": (inicio + duracion).isoformat(timespec="minutes"),
        }
    )
    error = None
    if request.method == "POST":
        laboratorio_id = formulario.identificador("laboratorio_id")
        usuario_id = formulario.identificador("usuario_id")
        desde = formulario.fecha("inicio")
        hasta = formulario.fecha("fin")
        motivo = formulario.texto("motivo", 200)
        if not formulario.errores:
            try:
                ReservaLaboratorioService.reservar(
                    laboratorio_id, usuario_id, desde, hasta, motivo
                )
            except ReglaNegocio as rechazo:
                error = str(rechazo)
            else:
                flash("Reserva de laboratorio registrada.", "success")
                return redirect(
                    url_for(
                        "laboratorios.agenda",
                        laboratorio_id=laboratorio_id,
                        dia=desde.date().isoformat(),
                    )
                )

    laboratorios = db.session.scalars(
        db.select(Laboratorio).order_by(Laboratorio.codigo)
    ).all()
    usuarios = db.session.scalars(
        db.select(Usuario)
        .filter_by(activo=True)
        .order_by(Usuario.apellidos, Usuario.nombres)
    ).all()
    return render_template(
        "laboratorios/reserva.html",
        formulario=formulario,
        error=error,
        laboratorios=laboratorios,
        usuarios=usuarios,
        fecha_minima=ahora.isoformat(timespec="minutes"),
        horas_minimas=HORAS_MINIMAS_AULA,
        horas_maximas=HORAS_MAXIMAS_AULA,
    ), 422 if formulario.errores or error else 200


@bp.post("/reservas/<int:reserva_id>/cancelar")
def cancelar(reserva_id):
    try:
        ReservaLaboratorioService.cancelar(reserva_id)
    except ReglaNegocio as rechazo:
        flash(str(rechazo), "error")
    else:
        flash("Reserva cancelada. El horario quedó libre.", "success")
    return redirect(url_for("laboratorios.agenda"))
