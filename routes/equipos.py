from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from database.conexion import db
from models import Categoria, Equipo, Prestamo
from routes.formularios import Formulario, busqueda

bp = Blueprint("equipos", __name__, url_prefix="/equipos")


@bp.get("/")
def listar():
    """RF1 | RNF1 | CU-05"""
    q = busqueda()
    estado = request.args.get("estado", "")
    categoria = request.args.get("categoria", type=int)
    consulta = db.select(Equipo).options(joinedload(Equipo.categoria))
    if q:
        consulta = consulta.where(
            or_(
                Equipo.codigo.icontains(q, autoescape=True),
                Equipo.nombre.icontains(q, autoescape=True),
                Equipo.marca.icontains(q, autoescape=True),
                Equipo.modelo.icontains(q, autoescape=True),
            )
        )
    if estado in Equipo.ESTADOS:
        consulta = consulta.where(Equipo.estado == estado)
    if categoria is not None:
        consulta = consulta.where(Equipo.categoria_id == categoria)

    return render_template(
        "equipos/lista.html",
        pagina=db.paginate(
            consulta.order_by(Equipo.codigo), per_page=12, error_out=False
        ),
        categorias=db.session.scalars(
            db.select(Categoria).order_by(Categoria.nombre)
        ).all(),
        estados=Equipo.ESTADOS,
        q=q,
        estado=estado,
        categoria=categoria,
    )


@bp.route("/nuevo", methods=["GET", "POST"])
@bp.route("/<int:equipo_id>/editar", methods=["GET", "POST"])
def guardar(equipo_id=None):
    """RF1 | CU-01 | RN-01: registra y edita el inventario."""
    equipo = None
    if equipo_id is not None:
        equipo = db.session.get(
            Equipo, equipo_id, with_for_update=request.method == "POST"
        )
        if equipo is None:
            abort(404)

    formulario = Formulario(
        vars(equipo) if equipo else {"estado": Equipo.DISPONIBLE}
    )
    if request.method == "POST":
        codigo = formulario.codigo("codigo", 40)
        datos = {
            "codigo": codigo,
            "nombre": formulario.texto("nombre", 120),
            "descripcion": formulario.texto(
                "descripcion", 500, obligatorio=False
            ),
            "marca": formulario.texto("marca", 80),
            "modelo": formulario.texto("modelo", 80),
            "categoria_id": formulario.identificador("categoria_id"),
        }
        if (
            datos["categoria_id"]
            and db.session.get(Categoria, datos["categoria_id"]) is None
        ):
            formulario.errores["categoria_id"] = (
                "La categoría seleccionada no existe."
            )

        prestado = equipo is not None and (
            equipo.estado == Equipo.PRESTADO
            or db.session.scalar(
                db.select(Prestamo.id).filter_by(
                    equipo_id=equipo.id, estado=Prestamo.ACTIVO
                )
            )
            is not None
        )
        if prestado:
            if "estado" in request.form:
                formulario.errores["estado"] = (
                    "El estado solo cambia al registrar la devolución."
                )
        elif equipo is None or "estado" in request.form:
            datos["estado"] = formulario.opcion(
                "estado", Equipo.ESTADOS_MANUALES
            )

        if not formulario.errores:
            try:
                if equipo is None:
                    db.session.add(Equipo(**datos))
                else:
                    for campo, valor in datos.items():
                        setattr(equipo, campo, valor)
                db.session.commit()
            except IntegrityError as error:
                db.session.rollback()
                if error.orig.diag.constraint_name != "equipos_codigo_key":
                    raise
                formulario.errores["codigo"] = (
                    "Ya existe un equipo con ese código."
                )
            else:
                flash("Equipo guardado correctamente.", "success")
                return redirect(url_for("equipos.listar"))
        db.session.rollback()

    categorias = db.session.scalars(
        db.select(Categoria).order_by(Categoria.nombre)
    ).all()
    return render_template(
        "equipos/formulario.html",
        formulario=formulario,
        categorias=categorias,
        equipo=equipo,
        estados=Equipo.ESTADOS_MANUALES,
    ), 422 if formulario.errores else 200


@bp.post("/<int:equipo_id>/eliminar")
def eliminar(equipo_id):
    """RF1 | RNF2 | RN-11: solo elimina equipos sin historial."""
    equipo = db.session.get(Equipo, equipo_id, with_for_update=True)
    if equipo is None:
        abort(404)
    historial = db.session.scalar(
        db.select(Prestamo.id).filter_by(equipo_id=equipo.id).limit(1)
    )
    if historial is not None or equipo.estado == Equipo.PRESTADO:
        db.session.rollback()
        flash(
            "El equipo tiene historial de préstamos y debe conservarse.",
            "error",
        )
    else:
        db.session.delete(equipo)
        db.session.commit()
        flash("Equipo eliminado.", "success")
    return redirect(url_for("equipos.listar"))
