import logging
from logging.config import fileConfig

from alembic import context
from flask import current_app

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

migracion = current_app.extensions["migrate"]
motor = migracion.db.engine
metadatos = migracion.db.metadata


def incluir_tabla_del_laboratorio(nombre, tipo, padres):
    # Otras aplicaciones pueden tener sus propias tablas en el mismo esquema.
    return tipo != "table" or nombre in metadatos.tables


def omitir_revision_vacia(contexto, revision, directivas):
    if getattr(config.cmd_opts, "autogenerate", False):
        if directivas[0].upgrade_ops.is_empty():
            directivas.clear()
            logging.getLogger("alembic.env").info(
                "El esquema no tiene cambios."
            )


def aplicar_migraciones():
    with context.begin_transaction():
        context.run_migrations()


opciones = dict(migracion.configure_args)
opciones.setdefault("include_name", incluir_tabla_del_laboratorio)
opciones.setdefault("process_revision_directives", omitir_revision_vacia)

if context.is_offline_mode():
    context.configure(
        dialect_name=motor.dialect.name,
        target_metadata=metadatos,
        literal_binds=True,
        **opciones,
    )
    aplicar_migraciones()
else:
    with motor.connect() as conexion:
        context.configure(
            connection=conexion, target_metadata=metadatos, **opciones
        )
        aplicar_migraciones()
