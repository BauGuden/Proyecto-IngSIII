from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from sqlalchemy import event, func
from sqlalchemy.exc import IntegrityError

from config.fechas import ahora_local
from database.conexion import db
from models import Devolucion, Equipo, Prestamo, Usuario
from services import ReglaNegocio
from services.devolucion_service import DevolucionService
from services.horarios import siguiente_dia_habil
from services.prestamo_service import PrestamoService

INICIO = siguiente_dia_habil(
    ahora_local().replace(hour=10, minute=0, second=0, microsecond=0)
)
PREVISTA = siguiente_dia_habil(INICIO)


@pytest.fixture
def prestar(app, catalogo):
    usuario_id, equipo_id, _ = catalogo
    with app.app_context():
        return PrestamoService.registrar_prestamo(
            usuario_id, equipo_id, INICIO, PREVISTA
        )


def test_prestamo_exitoso_desde_flask(app, cliente, enviar, catalogo):
    usuario_id, equipo_id, _ = catalogo
    respuesta = enviar(
        "/prestamos/nuevo",
        {
            "usuario_id": usuario_id,
            "equipo_id": equipo_id,
            "fecha_prestamo": INICIO.isoformat(timespec="minutes"),
            "fecha_devolucion_prevista": PREVISTA.isoformat(
                timespec="minutes"
            ),
            "observaciones": "Con cable USB",
        },
    )
    assert respuesta.status_code == 302
    assert "Con cable USB" in cliente.get(respuesta.location).get_data(
        as_text=True
    )
    with app.app_context():
        prestamo = db.session.scalar(db.select(Prestamo))
        assert prestamo.estado == Prestamo.ACTIVO
        assert prestamo.usuario_id == usuario_id
        assert db.session.get(Equipo, equipo_id).estado == Equipo.PRESTADO


def test_equipo_no_disponible(app, catalogo):
    usuario_id, equipo_id, _ = catalogo
    with app.app_context():
        db.session.get(Equipo, equipo_id).estado = Equipo.MANTENIMIENTO
        db.session.commit()
        with pytest.raises(ReglaNegocio, match="no está disponible"):
            PrestamoService.registrar_prestamo(
                usuario_id, equipo_id, INICIO, PREVISTA
            )
        assert db.session.scalar(db.select(func.count(Prestamo.id))) == 0


def test_usuario_inactivo(app, catalogo):
    usuario_id, equipo_id, _ = catalogo
    with app.app_context():
        db.session.get(Usuario, usuario_id).activo = False
        db.session.commit()
        with pytest.raises(ReglaNegocio, match="inactivo"):
            PrestamoService.registrar_prestamo(
                usuario_id, equipo_id, INICIO, PREVISTA
            )
        assert db.session.get(Equipo, equipo_id).estado == Equipo.DISPONIBLE


def test_fechas_invalidas(app, catalogo):
    usuario_id, equipo_id, _ = catalogo
    with app.app_context():
        with pytest.raises(ReglaNegocio, match="posterior"):
            PrestamoService.registrar_prestamo(
                usuario_id, equipo_id, INICIO, INICIO
            )
        prestamo_id = PrestamoService.registrar_prestamo(
            usuario_id, equipo_id, INICIO, PREVISTA
        )
        with pytest.raises(ReglaNegocio, match="anterior"):
            DevolucionService.registrar_devolucion(
                prestamo_id,
                INICIO - timedelta(minutes=1),
                Devolucion.BUENO,
            )
        assert db.session.get(Prestamo, prestamo_id).estado == Prestamo.ACTIVO


def test_prestamo_duplicado_rechazado_por_servicio_e_indice(
    app, catalogo, prestar
):
    usuario_id, equipo_id, _ = catalogo
    with app.app_context():
        with pytest.raises(ReglaNegocio, match="no está disponible"):
            PrestamoService.registrar_prestamo(
                usuario_id, equipo_id, INICIO, PREVISTA
            )
        with pytest.raises(IntegrityError) as error:
            with db.session.begin():
                db.session.add(
                    Prestamo(
                        usuario_id=usuario_id,
                        equipo_id=equipo_id,
                        fecha_prestamo=INICIO,
                        fecha_devolucion_prevista=PREVISTA,
                        estado=Prestamo.ACTIVO,
                    )
                )
        assert (
            error.value.orig.diag.constraint_name
            == "ux_prestamo_equipo_activo"
        )
        assert db.session.scalars(db.select(Prestamo.id)).all() == [prestar]


def test_prestamos_simultaneos(app, catalogo):
    usuario_id, equipo_id, _ = catalogo
    with app.app_context():
        segundo = Usuario(
            ci="CI-002",
            nombres="Otra",
            apellidos="Persona",
            correo="otra@example.test",
            tipo_usuario="DOCENTE",
        )
        db.session.add(segundo)
        db.session.flush()
        segundo_id = segundo.id
        db.session.commit()

    comenzar = Barrier(2, timeout=10)

    def intentar(id_usuario):
        with app.app_context():
            comenzar.wait()
            try:
                PrestamoService.registrar_prestamo(
                    id_usuario, equipo_id, INICIO, PREVISTA
                )
            except ReglaNegocio:
                return False
            return True

    with ThreadPoolExecutor(max_workers=2) as grupo:
        assert sorted(grupo.map(intentar, [usuario_id, segundo_id])) == [
            False,
            True,
        ]
    with app.app_context():
        assert db.session.scalar(db.select(func.count(Prestamo.id))) == 1
        assert db.session.get(Equipo, equipo_id).estado == Equipo.PRESTADO


@pytest.mark.parametrize(
    "condicion,estado",
    [
        (Devolucion.BUENO, Equipo.DISPONIBLE),
        (Devolucion.DANADO, Equipo.MANTENIMIENTO),
    ],
)
def test_devolucion_desde_flask(
    app, cliente, enviar, catalogo, prestar, condicion, estado
):
    _, equipo_id, _ = catalogo
    respuesta = enviar(
        "/devoluciones/nueva",
        {
            "prestamo_id": prestar,
            "fecha_devolucion": INICIO.isoformat(timespec="minutes"),
            "condicion_equipo": condicion,
            "observaciones": "Revisión al recibir",
        },
    )
    assert respuesta.status_code == 302
    assert "Revisión al recibir" in cliente.get(respuesta.location).get_data(
        as_text=True
    )
    with app.app_context():
        prestamo = db.session.get(Prestamo, prestar)
        assert prestamo.estado == Prestamo.FINALIZADO
        assert prestamo.devolucion.condicion_equipo == condicion
        assert db.session.get(Equipo, equipo_id).estado == estado


def test_devolucion_duplicada_rechazada_por_servicio_y_unique(app, prestar):
    with app.app_context():
        DevolucionService.registrar_devolucion(
            prestar, INICIO, Devolucion.BUENO
        )
        with pytest.raises(ReglaNegocio, match="ya tiene una devolución"):
            DevolucionService.registrar_devolucion(
                prestar, INICIO, Devolucion.BUENO
            )
        with pytest.raises(IntegrityError) as error:
            with db.session.begin():
                db.session.add(
                    Devolucion(
                        prestamo_id=prestar,
                        fecha_devolucion=INICIO,
                        condicion_equipo=Devolucion.BUENO,
                    )
                )
        assert (
            error.value.orig.diag.constraint_name
            == "devoluciones_prestamo_id_key"
        )


def test_equipo_con_historial_protegido(app, enviar, catalogo, prestar):
    _, equipo_id, categoria_id = catalogo
    editar = f"/equipos/{equipo_id}/editar"
    assert (
        enviar(
            editar,
            {
                "codigo": "EQ-01",
                "nombre": "Arduino",
                "marca": "Arduino",
                "modelo": "Uno",
                "categoria_id": categoria_id,
                "estado": "DISPONIBLE",
            },
        ).status_code
        == 422
    )
    eliminar = f"/equipos/{equipo_id}/eliminar"
    assert enviar(eliminar, {}, formulario=editar).status_code == 302
    with app.app_context():
        assert db.session.get(Equipo, equipo_id).estado == Equipo.PRESTADO
    with app.app_context():
        DevolucionService.registrar_devolucion(
            prestar, INICIO, Devolucion.BUENO
        )
    assert enviar(eliminar, {}, formulario=editar).status_code == 302
    with app.app_context():
        assert db.session.get(Equipo, equipo_id).estado == Equipo.DISPONIBLE
        assert db.session.get(Prestamo, prestar).devolucion is not None


def fallar_al_confirmar(sesion):
    raise RuntimeError("Fallo de prueba antes de confirmar")


def test_rollback_de_prestamo(app, catalogo):
    usuario_id, equipo_id, _ = catalogo
    with app.app_context():
        event.listen(
            db.session(), "before_commit", fallar_al_confirmar, once=True
        )
        with pytest.raises(RuntimeError, match="Fallo de prueba"):
            PrestamoService.registrar_prestamo(
                usuario_id, equipo_id, INICIO, PREVISTA
            )
        assert db.session.scalar(db.select(func.count(Prestamo.id))) == 0
        assert db.session.get(Equipo, equipo_id).estado == Equipo.DISPONIBLE


def test_rollback_de_devolucion(app, catalogo, prestar):
    _, equipo_id, _ = catalogo
    with app.app_context():
        event.listen(
            db.session(), "before_commit", fallar_al_confirmar, once=True
        )
        with pytest.raises(RuntimeError, match="Fallo de prueba"):
            DevolucionService.registrar_devolucion(
                prestar, INICIO, Devolucion.DANADO
            )
        assert db.session.scalar(db.select(func.count(Devolucion.id))) == 0
        assert db.session.get(Prestamo, prestar).estado == Prestamo.ACTIVO
        assert db.session.get(Equipo, equipo_id).estado == Equipo.PRESTADO


def test_clave_foranea_impide_registro_huerfano(app, catalogo):
    _, equipo_id, _ = catalogo
    with app.app_context():
        with pytest.raises(IntegrityError) as error:
            with db.session.begin():
                db.session.add(
                    Prestamo(
                        usuario_id=999,
                        equipo_id=equipo_id,
                        fecha_prestamo=INICIO,
                        fecha_devolucion_prevista=PREVISTA,
                    )
                )
        assert error.value.orig.sqlstate == "23503"
