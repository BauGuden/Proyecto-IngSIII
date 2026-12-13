from sqlalchemy import func, inspect

from config.fechas import ahora_local
from database.conexion import db
from database.seed.demo import cargar_demostracion
from models import (
    Categoria,
    Devolucion,
    Equipo,
    Laboratorio,
    Prestamo,
    Usuario,
)


def test_demostracion_idempotente_y_consultas(app, cliente):
    with app.app_context():
        cargar_demostracion()
        cargar_demostracion()
        assert set(inspect(db.engine).get_table_names()) == {
            "alembic_version",
            *db.metadata.tables,
        }
        for modelo, cantidad in (
            (Categoria, 5),
            (Equipo, 15),
            (Laboratorio, 2),
            (Usuario, 10),
            (Prestamo, 7),
            (Devolucion, 3),
        ):
            assert (
                db.session.scalar(db.select(func.count(modelo.id))) == cantidad
            )
        activos = db.session.scalars(
            db.select(Prestamo).filter_by(estado=Prestamo.ACTIVO)
        ).all()
        assert (
            sum(prestamo.esta_vencido(ahora_local()) for prestamo in activos)
            == 2
        )

    for ruta in (
        "/",
        "/equipos/",
        "/equipos/?pagina=2",
        "/equipos/categorias/",
        "/usuarios/",
        "/laboratorios/",
        "/laboratorios/reservas/",
        "/prestamos/?vista=vencidos",
        "/prestamos/?vista=finalizados",
        "/devoluciones/",
        "/devoluciones/?condicion=DANADO&q=ViewSonic",
    ):
        assert cliente.get(ruta).status_code == 200, ruta
