from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload

from config.fechas import ahora_local
from database.conexion import db
from models import Devolucion, Equipo, Prestamo, Usuario
from routes.formularios import Formulario, busqueda
from services import ReglaNegocio
from services.devolucion_service import DevolucionService

bp = Blueprint("devoluciones", __name__, url_prefix="/devoluciones")


@bp.get("/")
def listar():
    """RF4 | RNF1 | CU-06"""
    q = busqueda()
    condicion = request.args.get("condicion", "")
    consulta = db.select(Devolucion).options(
        joinedload(Devolucion.prestamo).joinedload(Prestamo.equipo),
        joinedload(Devolucion.prestamo).joinedload(Prestamo.usuario),
    )
    if q:
        consulta = (
            consulta.join(Devolucion.prestamo)
            .join(Prestamo.equipo)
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
    if condicion in Devolucion.CONDICIONES:
        consulta = consulta.where(Devolucion.condicion_equipo == condicion)
    consulta = consulta.order_by(
        Devolucion.fecha_devolucion.desc(), Devolucion.id.desc()
    )
    return render_template(
        "devoluciones/lista.html",
        q=q,
        condicion=condicion,
        condiciones=Devolucion.CONDICIONES,
        pagina=db.paginate(consulta, per_page=12, error_out=False),
    )


@bp.route("/nueva", methods=["GET", "POST"])
def registrar():
    """RF4 | CU-04 | MC-02"""
    formulario = Formulario(
        {
            "prestamo_id": request.args.get("prestamo_id", type=int),
            "fecha_devolucion": ahora_local().strftime("%Y-%m-%dT%H:%M"),
            "condicion_equipo": Devolucion.BUENO,
        }
    )
    error = None
    if request.method == "POST":
        prestamo_id = formulario.identificador("prestamo_id")
        fecha = formulario.fecha("fecha_devolucion")
        condicion = formulario.opcion(
            "condicion_equipo", Devolucion.CONDICIONES
        )
        observaciones = formulario.texto(
            "observaciones", 500, obligatorio=False
        )
        if not formulario.errores:
            try:
                DevolucionService.registrar_devolucion(
                    prestamo_id,
                    fecha,
                    condicion,
                    observaciones,
                )
            except ReglaNegocio as rechazo:
                error = str(rechazo)
            else:
                estado = (
                    "disponible"
                    if condicion == Devolucion.BUENO
                    else "en mantenimiento"
                )
                flash(
                    f"Devolución registrada. El equipo está {estado}.",
                    "success",
                )
                return redirect(
                    url_for("prestamos.detalle", prestamo_id=prestamo_id)
                )

    prestamos = db.session.scalars(
        db.select(Prestamo)
        .filter_by(estado=Prestamo.ACTIVO)
        .options(joinedload(Prestamo.usuario), joinedload(Prestamo.equipo))
        .order_by(Prestamo.fecha_devolucion_prevista, Prestamo.id)
    ).all()
    return render_template(
        "devoluciones/formulario.html",
        formulario=formulario,
        error=error,
        prestamos=prestamos,
        condiciones=Devolucion.CONDICIONES,
    ), 422 if formulario.errores or error else 200
