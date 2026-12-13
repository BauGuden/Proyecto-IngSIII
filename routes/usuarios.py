import re

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from config.fechas import ahora_local
from database.conexion import db
from models import Prestamo, Usuario
from routes.formularios import Formulario, busqueda

bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")
CORREO_VALIDO = re.compile(r"[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+")


@bp.get("/")
def listar():
    """RF2 | RNF1 | CU-02"""
    q = busqueda()
    estado = request.args.get("estado", "")
    tipo = request.args.get("tipo", "")
    consulta = db.select(Usuario)
    if q:
        nombre_completo = func.concat_ws(
            " ", Usuario.nombres, Usuario.apellidos
        )
        consulta = consulta.where(
            or_(
                nombre_completo.icontains(q, autoescape=True),
                Usuario.ci.icontains(q, autoescape=True),
                Usuario.correo.icontains(q, autoescape=True),
                Usuario.matricula.icontains(q, autoescape=True),
            )
        )
    if estado in ("activo", "inactivo"):
        consulta = consulta.where(Usuario.activo == (estado == "activo"))
    if tipo in Usuario.TIPOS:
        consulta = consulta.where(Usuario.tipo_usuario == tipo)

    consulta = consulta.order_by(
        Usuario.apellidos, Usuario.nombres, Usuario.id
    )
    return render_template(
        "usuarios/lista.html",
        pagina=db.paginate(consulta, per_page=12, error_out=False),
        q=q,
        estado=estado,
        tipo=tipo,
        tipos=Usuario.TIPOS,
    )


@bp.route("/nuevo", methods=["GET", "POST"])
@bp.route("/<int:usuario_id>/editar", methods=["GET", "POST"])
def guardar(usuario_id=None):
    """RF2 | CU-02 | RN-02: registra y edita los datos del prestatario."""
    usuario = (
        db.get_or_404(Usuario, usuario_id) if usuario_id is not None else None
    )
    formulario = Formulario(vars(usuario) if usuario else None)
    if request.method == "POST":
        ci = formulario.codigo("ci", 30)
        correo = formulario.texto("correo", 254)
        if correo and not CORREO_VALIDO.fullmatch(correo):
            formulario.errores["correo"] = "Escribe un correo válido."
        datos = {
            "ci": ci,
            "nombres": formulario.nombre_persona("nombres"),
            "apellidos": formulario.nombre_persona("apellidos"),
            "correo": correo,
            "matricula": formulario.texto("matricula", 30, obligatorio=False),
            "tipo_usuario": formulario.opcion("tipo_usuario", Usuario.TIPOS),
        }
        if not formulario.errores:
            try:
                if usuario is None:
                    db.session.add(Usuario(**datos))
                else:
                    for campo, valor in datos.items():
                        setattr(usuario, campo, valor)
                db.session.commit()
            except IntegrityError as error:
                db.session.rollback()
                if error.orig.diag.constraint_name != "usuarios_ci_key":
                    raise
                formulario.errores["ci"] = (
                    "Ya existe un usuario con ese carnet."
                )
            else:
                flash("Usuario guardado correctamente.", "success")
                return redirect(url_for("usuarios.listar"))

    return render_template(
        "usuarios/formulario.html",
        formulario=formulario,
        usuario=usuario,
        tipos=Usuario.TIPOS,
    ), 422 if formulario.errores else 200


@bp.post("/<int:usuario_id>/estado")
def cambiar_estado(usuario_id):
    """RF2 | RN-03: actualiza la habilitación para futuros préstamos."""
    usuario = db.session.get(Usuario, usuario_id, with_for_update=True)
    if usuario is None:
        abort(404)
    estado = request.form.get("activo")
    if estado not in ("si", "no"):
        abort(400)
    usuario.activo = estado == "si"
    db.session.commit()
    flash(
        "Usuario activado." if estado == "si" else "Usuario desactivado.",
        "success",
    )
    return redirect(url_for("usuarios.listar"))


@bp.get("/<int:usuario_id>/historial")
def historial(usuario_id):
    """RF2 | CU-06: lista préstamos y devoluciones del prestatario."""
    usuario = db.get_or_404(Usuario, usuario_id)
    consulta = (
        db.select(Prestamo)
        .filter_by(usuario_id=usuario.id)
        .options(joinedload(Prestamo.equipo), joinedload(Prestamo.devolucion))
        .order_by(Prestamo.fecha_prestamo.desc(), Prestamo.id.desc())
    )
    return render_template(
        "usuarios/historial.html",
        usuario=usuario,
        ahora=ahora_local(),
        pagina=db.paginate(consulta, per_page=12, error_out=False),
    )
