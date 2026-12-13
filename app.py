from secrets import token_hex

from flask import Flask, render_template
from flask_wtf.csrf import CSRFError, CSRFProtect
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from config.env import cargar_entorno
from config.fechas import DIAS, MESES, ahora_local
from database.conexion import db, inicializar_base
from routes import blueprints


def create_app(configuracion=None):
    app = Flask(__name__)
    entorno = cargar_entorno()
    app.config.from_mapping(
        DATABASE_ENABLED=entorno.database_enabled,
        SECRET_KEY=entorno.secret_key or token_hex(32),
        SESSION_COOKIE_SAMESITE="Lax",
    )
    app.config.update(configuracion or {})
    inicializar_base(app, entorno)
    CSRFProtect(app)

    for blueprint in blueprints:
        app.register_blueprint(blueprint)

    @app.context_processor
    def datos_comunes():
        hoy = ahora_local()
        fecha = f"{DIAS[hoy.weekday()]}, {hoy.day} de {MESES[hoy.month - 1]}"
        return {"fecha_encabezado": fecha.capitalize()}

    @app.template_filter("fecha")
    def formatear_fecha(valor):
        return valor.strftime("%d/%m/%Y · %H:%M") if valor else "—"

    @app.template_filter("etiqueta")
    def formatear_etiqueta(valor):
        return {
            "DANADO": "Dañado",
            "BUENO": "Buen estado",
            "EN_USO": "En uso",
        }.get(valor, valor.capitalize())

    @app.errorhandler(CSRFError)
    def error_csrf(error):
        return render_template(
            "error.html",
            codigo=400,
            titulo="Formulario caducado o inválido",
            mensaje="Vuelve a abrir el formulario y envíalo de nuevo.",
        ), 400

    @app.errorhandler(404)
    def no_encontrado(error):
        return render_template(
            "error.html",
            codigo=404,
            titulo="Registro o página inexistente",
            mensaje="Revisa el enlace o vuelve al inicio.",
        ), 404

    @app.errorhandler(IntegrityError)
    def error_integridad(error):
        db.session.rollback()
        return render_template(
            "error.html",
            codigo=409,
            titulo="Conflicto al guardar",
            mensaje="El registro ya existe o está vinculado a otros datos.",
        ), 409

    @app.errorhandler(SQLAlchemyError)
    def error_base_datos(error):
        """RNF1 | RNF2: informa el fallo sin revelar datos de conexión."""
        db.session.rollback()
        app.logger.error("Error de base de datos: %s", type(error).__name__)
        return render_template(
            "error.html",
            codigo=503,
            titulo="No se pudo consultar la base de datos",
            mensaje="Revisa la conexión con PostgreSQL e inténtalo de nuevo.",
        ), 503

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
