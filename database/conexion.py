from pathlib import Path

from flask import Flask
from flask_migrate import Migrate, upgrade
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.engine import URL, make_url

from config.env import Entorno

db = SQLAlchemy()
migrate = Migrate(render_as_batch=False)
DIRECTORIO_MIGRACIONES = Path(__file__).with_name("migration")


def url_postgresql(entorno: Entorno) -> URL:
    if not entorno.db_database or not entorno.db_username:
        raise RuntimeError(
            "Configura DB_DATABASE y DB_USERNAME en el archivo .env."
        )
    return URL.create(
        "postgresql+psycopg",
        host=entorno.db_host,
        port=entorno.db_port,
        database=entorno.db_database,
        username=entorno.db_username,
        password=entorno.db_password,
    )


def inicializar_base(app: Flask, entorno: Entorno) -> None:
    uri = app.config.get("SQLALCHEMY_DATABASE_URI")
    url = make_url(uri or url_postgresql(entorno))
    if url.drivername != "postgresql+psycopg" or not url.database:
        raise RuntimeError("La aplicación requiere PostgreSQL con psycopg.")
    app.config["SQLALCHEMY_DATABASE_URI"] = url
    app.config.setdefault(
        "SQLALCHEMY_ENGINE_OPTIONS",
        {
            "pool_pre_ping": True,
            "connect_args": {
                "options": f'-c search_path="{entorno.db_schema}"'
            },
        },
    )
    db.init_app(app)
    migrate.init_app(app, db, directory=str(DIRECTORIO_MIGRACIONES))

    @app.cli.command("init-db")
    def init_db():
        """Aplica las migraciones en la base configurada."""
        upgrade()
