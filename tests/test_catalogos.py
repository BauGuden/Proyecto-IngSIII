from sqlalchemy import func

from app import create_app
from database.conexion import db
from models import Equipo, Usuario


def test_registro_edicion_y_busqueda_de_equipo(app, cliente, enviar, catalogo):
    _, _, categoria_id = catalogo
    datos = {
        "codigo": " eq-20 ",
        "nombre": "Pantalla portátil",
        "marca": "Demo",
        "modelo": "LCD",
        "categoria_id": categoria_id,
        "estado": "MANTENIMIENTO",
    }
    assert enviar("/equipos/nuevo", datos).status_code == 302
    with app.app_context():
        equipo = db.session.scalar(db.select(Equipo).filter_by(codigo="EQ-20"))
        assert equipo.estado == Equipo.MANTENIMIENTO
        equipo_id = equipo.id
    assert "Pantalla portátil" in cliente.get("/equipos/?q=EQ-20").get_data(
        as_text=True
    )
    assert "Pantalla portátil" not in cliente.get(
        "/equipos/?estado=DISPONIBLE"
    ).get_data(as_text=True)

    assert (
        enviar(
            f"/equipos/{equipo_id}/editar", {**datos, "estado": "DISPONIBLE"}
        ).status_code
        == 302
    )
    assert enviar("/equipos/nuevo", datos).status_code == 422
    with app.app_context():
        assert db.session.get(Equipo, equipo_id).estado == Equipo.DISPONIBLE


def test_registro_busqueda_y_estado_de_usuario(app, cliente, enviar):
    datos = {
        "ci": " demo-11 ",
        "nombres": "Ana",
        "apellidos": "Ejemplo",
        "correo": "ana@example.test",
        "matricula": "FIC-1",
        "tipo_usuario": "ESTUDIANTE",
    }
    assert (
        enviar("/usuarios/nuevo", {**datos, "correo": "invalido"}).status_code
        == 422
    )
    assert enviar("/usuarios/nuevo", datos).status_code == 302
    assert enviar("/usuarios/nuevo", datos).status_code == 422
    with app.app_context():
        usuario = db.session.scalar(db.select(Usuario).filter_by(ci="DEMO-11"))
        assert usuario.activo
        assert usuario.matricula == "FIC-1"
        usuario_id = usuario.id

    assert "Ana Ejemplo" in cliente.get("/usuarios/?q=Ana+Ejemplo").get_data(
        as_text=True
    )
    ruta = f"/usuarios/{usuario_id}/estado"
    assert (
        enviar(ruta, {"activo": "no"}, formulario="/usuarios/").status_code
        == 302
    )
    assert "Ana Ejemplo" in cliente.get("/usuarios/?estado=inactivo").get_data(
        as_text=True
    )
    assert (
        enviar(ruta, {"activo": "si"}, formulario="/usuarios/").status_code
        == 302
    )
    assert "Aún no hay préstamos" in cliente.get(
        f"/usuarios/{usuario_id}/historial"
    ).get_data(as_text=True)


def test_registros_persisten_en_otra_instancia(app, enviar, catalogo):
    _, _, categoria_id = catalogo
    assert (
        enviar(
            "/equipos/nuevo",
            {
                "codigo": "EQ-PERSISTE",
                "nombre": "Router",
                "marca": "Demo",
                "modelo": "R1",
                "categoria_id": categoria_id,
                "estado": "DISPONIBLE",
            },
        ).status_code
        == 302
    )
    nueva_instancia = create_app(
        {
            "SQLALCHEMY_DATABASE_URI": app.config["SQLALCHEMY_DATABASE_URI"],
            "SQLALCHEMY_ENGINE_OPTIONS": app.config[
                "SQLALCHEMY_ENGINE_OPTIONS"
            ],
        }
    )
    with nueva_instancia.app_context():
        assert db.session.scalar(db.select(func.count(Equipo.id))) == 2
        assert db.session.scalar(
            db.select(Equipo).filter_by(codigo="EQ-PERSISTE")
        )
        db.session.remove()
        db.engine.dispose()


def test_post_sin_csrf_rechazado(cliente):
    respuesta = cliente.post("/equipos/nuevo", data={"codigo": "SIN-TOKEN"})
    assert respuesta.status_code == 400
    assert "Formulario caducado o inválido" in respuesta.get_data(as_text=True)
