from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload

from config.fechas import ahora_local
from database.conexion import db
from models import Equipo, Prestamo, Usuario
from routes.formularios import Formulario, busqueda
from services import ReglaNegocio
from services.horarios import HORAS_MAXIMAS_EQUIPO, siguiente_dia_habil
from services.prestamo_service import PrestamoService

bp = Blueprint("prestamos", __name__, url_prefix="/prestamos")
VISTAS = {
    "activos": "Activos",
    "vencidos": "Vencidos",
    "finalizados": "Finalizados",
}


@bp.get("/")
def listar():
    """RF3 | RNF1 | CU-06"""
    vista = request.args.get("vista", "activos")
    if vista not in VISTAS:
        vista = "activos"
    q = busqueda()
    ahora = ahora_local()
    estado = Prestamo.FINALIZADO if vista == "finalizados" else Prestamo.ACTIVO
    consulta = (
        db.select(Prestamo)
        .filter_by(estado=estado)
        .options(
            joinedload(Prestamo.equipo),
            joinedload(Prestamo.usuario),
            joinedload(Prestamo.devolucion),
        )
    )
    if vista == "vencidos":
        consulta = consulta.where(Prestamo.fecha_devolucion_prevista < ahora)
    if q:
        consulta = (
            consulta.join(Prestamo.equipo)
            .join(Prestamo.usuario)
            .where(
                or_(
                    Equipo.nombre.icontains(q, autoescape=True),
                    Equipo.codigo.icontains(q, autoescape=True),
                    func.concat_ws(
                        " ", Usuario.nombres, Usuario.apellidos
                    ).icontains(
                        q,
                        autoescape=True,
                    ),
                )
            )
        )
    consulta = consulta.order_by(
        Prestamo.fecha_prestamo.desc(), Prestamo.id.desc()
    )
    return render_template(
        "prestamos/lista.html",
        vista=vista,
        vistas=VISTAS,
        q=q,
        ahora=ahora,
        pagina=db.paginate(consulta, per_page=12, error_out=False),
    )


@bp.route("/nuevo", methods=["GET", "POST"])
def registrar():
    """RF3 | CU-03 | MC-01"""
    ahora = ahora_local()
    inicio = ahora if ahora.weekday() < 5 else siguiente_dia_habil(ahora)
    formulario = Formulario(
        {
            "equipo_id": request.args.get("equipo_id", type=int),
            "fecha_prestamo": inicio.strftime("%Y-%m-%dT%H:%M"),
            "fecha_devolucion_prevista": siguiente_dia_habil(inicio).strftime(
                "%Y-%m-%dT%H:%M"
            ),
        }
    )
    error = None
    if request.method == "POST":
        usuario_id = formulario.identificador("usuario_id")
        equipo_id = formulario.identificador("equipo_id")
        fecha = formulario.fecha("fecha_prestamo")
        prevista = formulario.fecha("fecha_devolucion_prevista")
        observaciones = formulario.texto(
            "observaciones", 500, obligatorio=False
        )
        if not formulario.errores:
            try:
                prestamo_id = PrestamoService.registrar_prestamo(
                    usuario_id,
                    equipo_id,
                    fecha,
                    prevista,
                    observaciones,
                )
            except ReglaNegocio as rechazo:
                error = str(rechazo)
            else:
                flash(
                    "Préstamo registrado. El equipo figura como prestado.",
                    "success",
                )
                return redirect(
                    url_for("prestamos.detalle", prestamo_id=prestamo_id)
                )

    usuarios = db.session.scalars(
        db.select(Usuario)
        .filter_by(activo=True)
        .order_by(Usuario.apellidos, Usuario.nombres)
    ).all()
    equipos = db.session.scalars(
        db.select(Equipo)
        .filter_by(estado=Equipo.DISPONIBLE)
        .order_by(Equipo.codigo)
    ).all()
    return render_template(
        "prestamos/formulario.html",
        formulario=formulario,
        error=error,
        usuarios=usuarios,
        equipos=equipos,
        fecha_minima=ahora.date().isoformat() + "T00:00",
        horas_maximas=HORAS_MAXIMAS_EQUIPO,
    ), 422 if formulario.errores or error else 200


@bp.get("/<int:prestamo_id>")
def detalle(prestamo_id):
    """CU-06: muestra el registro junto con su devolución, si existe."""
    prestamo = db.get_or_404(Prestamo, prestamo_id)
    return render_template(
        "prestamos/detalle.html", prestamo=prestamo, ahora=ahora_local()
    )
