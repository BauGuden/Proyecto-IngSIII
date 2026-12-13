import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

ARCHIVO_ENV = Path(__file__).resolve().parents[1] / ".env"


@dataclass(frozen=True)
class Entorno:
    database_enabled: bool
    db_host: str
    db_port: int
    db_database: str | None
    db_username: str | None
    db_password: str | None = field(repr=False)
    db_schema: str
    db_test_database: str | None
    secret_key: str | None = field(repr=False)


def cargar_entorno() -> Entorno:
    """Lee el .env del proyecto y valida los tipos de configuración."""
    load_dotenv(ARCHIVO_ENV)

    try:
        puerto = int(os.getenv("DB_PORT", "5432"))
    except ValueError:
        raise RuntimeError("DB_PORT debe ser un número de puerto.") from None
    if not 1 <= puerto <= 65535:
        raise RuntimeError("DB_PORT debe estar entre 1 y 65535.")

    esquema = os.getenv("DB_SCHEMA", "public").strip()
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,62}", esquema):
        raise RuntimeError("DB_SCHEMA debe ser un nombre de esquema válido.")

    habilitada = os.getenv("DATABASE_ENABLED", "false").strip().lower()
    if habilitada not in {"true", "false"}:
        raise RuntimeError("DATABASE_ENABLED debe ser true o false.")

    return Entorno(
        database_enabled=habilitada == "true",
        db_host=os.getenv("DB_HOST", "localhost").strip(),
        db_port=puerto,
        db_database=os.getenv("DB_DATABASE", "").strip() or None,
        db_username=os.getenv("DB_USERNAME", "").strip() or None,
        db_password=os.getenv("DB_PASSWORD"),
        db_schema=esquema,
        db_test_database=os.getenv("DB_TEST_DATABASE", "").strip() or None,
        secret_key=os.getenv("SECRET_KEY"),
    )
