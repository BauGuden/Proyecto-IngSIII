import re
from uuid import uuid4

import pytest
from flask_migrate import upgrade
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.schema import CreateSchema, DropSchema

from app import create_app
from config.env import cargar_entorno
from database.conexion import db, url_postgresql
from models import Categoria, Equipo, Usuario


@pytest.fixture(scope="session")
def motor_pruebas():
    entorno = cargar_entorno()
    principal = url_postgresql(entorno)
    base_pruebas = entorno.db_test_database or f"{principal.database}_test"
    if base_pruebas == principal.database:
        pytest.fail("DB_TEST_DATABASE debe indicar una base independiente.")
    url = principal.set(database=base_pruebas)
    motor = create_engine(url)
    try:
        motor.connect().close()
    except OperationalError:
        motor.dispose()
        pytest.fail(
            f"Revisa la conexión a la base de pruebas {base_pruebas}.",
            pytrace=False,
        )
    yield url, motor
    motor.dispose()


@pytest.fixture
def app(motor_pruebas):
    url, motor = motor_pruebas
    esquema = f"pruebas_{uuid4().hex}"
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": url,
            "SQLALCHEMY_ENGINE_OPTIONS": {
                "connect_args": {"options": f"-c search_path={esquema}"}
            },
        }
    )
    with motor.begin() as conexion:
        conexion.execute(CreateSchema(esquema))
    try:
        with app.app_context():
            upgrade()
        yield app
    finally:
        with app.app_context():
            db.engine.dispose()
        with motor.begin() as conexion:
            conexion.execute(DropSchema(esquema, cascade=True))


@pytest.fixture
def cliente(app):
    return app.test_client()


@pytest.fixture
def enviar(cliente):
    def enviar_formulario(ruta, datos, *, formulario=None):
        pagina = cliente.get(formulario or ruta)
        assert pagina.status_code == 200
        token = re.search(
            r'name="csrf_token" value="([^"]+)"', pagina.get_data(as_text=True)
        )
        assert token
        return cliente.post(ruta, data={"csrf_token": token[1], **datos})

    return enviar_formulario


@pytest.fixture
def catalogo(app):
    with app.app_context():
        categoria = Categoria(nombre="Pruebas")
        equipo = Equipo(
            codigo="EQ-01",
            nombre="Arduino",
            marca="Arduino",
            modelo="Uno",
            categoria=categoria,
        )
        usuario = Usuario(
            ci="CI-001",
            nombres="Persona",
            apellidos="Ficticia",
            tipo_usuario="ESTUDIANTE",
            correo="persona@example.test",
        )
        db.session.add_all([categoria, equipo, usuario])
        db.session.flush()
        ids = usuario.id, equipo.id, categoria.id
        db.session.commit()
        return ids
