from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from database.conexion import db
from models import Categoria, Equipo
from routes.formularios import Formulario

bp = Blueprint("categorias", __name__, url_prefix="/equipos/categorias")


@bp.get("/")
def listar():
    consulta = (
        db.select(Categoria, func.count(Equipo.id))
        .outerjoin(Equipo)
        .group_by(Categoria.id)
        .order_by(Categoria.nombre)
    )
    return render_template(
        "categorias/lista.html", categorias=db.session.execute(consulta).all()
    )


@bp.route("/nueva", methods=["GET", "POST"])
@bp.route("/<int:categoria_id>/editar", methods=["GET", "POST"])
def guardar(categoria_id=None):
    """RF1 | CU-01: mantiene el catálogo de categorías."""
    categoria = (
        db.get_or_404(Categoria, categoria_id)
        if categoria_id is not None
        else None
    )
    formulario = Formulario(vars(categoria) if categoria else None)
    if request.method == "POST":
        nombre = formulario.texto("nombre", 80)
        descripcion = formulario.texto("descripcion", 500, obligatorio=False)
        if not formulario.errores:
            try:
                if categoria is None:
                    db.session.add(
                        Categoria(nombre=nombre, descripcion=descripcion)
                    )
                else:
                    categoria.nombre = nombre
                    categoria.descripcion = descripcion
                db.session.commit()
            except IntegrityError as error:
                db.session.rollback()
                if error.orig.diag.constraint_name != "categorias_nombre_key":
                    raise
                formulario.errores["nombre"] = (
                    "Ya existe una categoría con ese nombre."
                )
            else:
                flash("Categoría guardada correctamente.", "success")
                return redirect(url_for("categorias.listar"))

    return render_template(
        "categorias/formulario.html",
        formulario=formulario,
        categoria=categoria,
    ), 422 if formulario.errores else 200
