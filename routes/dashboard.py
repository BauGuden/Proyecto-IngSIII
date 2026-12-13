from flask import Blueprint, render_template
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from config.fechas import ahora_local
from database.conexion import db
from models import Devolucion, Equipo, Prestamo, Usuario

bp = Blueprint("dashboard", __name__)


@bp.get("/")
def inicio():
    """RNF1 | CU-05 | CU-06: disponibilidad y últimos movimientos."""
    ahora = ahora_local()
    estados = dict(
        db.session.execute(
            db.select(Equipo.estado, func.count(Equipo.id)).group_by(
                Equipo.estado
            )
        ).all()
    )
    equipos = {estado: estados.get(estado, 0) for estado in Equipo.ESTADOS}
    activos = db.select(func.count(Prestamo.id)).where(
        Prestamo.estado == Prestamo.ACTIVO
    )
    prestamos = db.session.scalars(
        db.select(Prestamo)
        .options(joinedload(Prestamo.usuario), joinedload(Prestamo.equipo))
        .order_by(Prestamo.fecha_prestamo.desc(), Prestamo.id.desc())
        .limit(6)
    ).all()
    devoluciones = db.session.scalars(
        db.select(Devolucion)
        .options(
            joinedload(Devolucion.prestamo).joinedload(Prestamo.usuario),
            joinedload(Devolucion.prestamo).joinedload(Prestamo.equipo),
        )
        .order_by(Devolucion.fecha_devolucion.desc(), Devolucion.id.desc())
        .limit(6)
    ).all()
    movimientos = [(p.fecha_prestamo, p, None) for p in prestamos]
    movimientos.extend(
        (d.fecha_devolucion, d.prestamo, d) for d in devoluciones
    )
    movimientos.sort(
        key=lambda fila: (fila[0], fila[2] is not None), reverse=True
    )

    return render_template(
        "dashboard.html",
        equipos=equipos,
        total=sum(equipos.values()),
        usuarios=db.session.scalar(db.select(func.count(Usuario.id))),
        activos=db.session.scalar(activos),
        vencidos=db.session.scalar(
            activos.where(Prestamo.fecha_devolucion_prevista < ahora)
        ),
        movimientos=movimientos[:6],
        ahora=ahora,
    )
