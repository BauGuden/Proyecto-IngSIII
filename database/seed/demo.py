from datetime import timedelta

from flask_migrate import upgrade

from app import create_app
from config.fechas import ahora_local
from database.conexion import db
from models import (
    Categoria,
    Devolucion,
    Equipo,
    Laboratorio,
    Prestamo,
    Usuario,
)
from services.devolucion_service import DevolucionService
from services.horarios import siguiente_dia_habil
from services.prestamo_service import PrestamoService

CATEGORIAS = {
    "Computación": "Computadoras y periféricos para prácticas de informática.",
    "Audiovisual": "Equipos de proyección y accesorios de video.",
    "Electrónica": "Instrumentos de medición y placas de desarrollo.",
    "Redes": "Equipos para prácticas de conectividad.",
    "Herramientas": "Herramientas para montaje y mantenimiento.",
}

EQUIPOS = (
    ("Computadora portátil ThinkPad", "Lenovo", "E14", "Computación"),
    ("Computadora portátil Latitude", "Dell", "5440", "Computación"),
    ("Proyector PowerLite", "Epson", "X49", "Audiovisual"),
    ("Proyector ViewSonic", "ViewSonic", "PA503S", "Audiovisual"),
    ("Multímetro digital Fluke", "Fluke", "117", "Electrónica"),
    ("Multímetro UNI-T", "UNI-T", "UT39A", "Electrónica"),
    ("Placa Arduino UNO", "Arduino", "UNO R3", "Electrónica"),
    ("Raspberry Pi 4", "Raspberry Pi", "4 Model B", "Electrónica"),
    ("Placa Arduino Mega", "Arduino", "Mega 2560", "Electrónica"),
    ("Cable HDMI de 2 m", "UGREEN", "HDMI 2.0", "Audiovisual"),
    ("Teclado USB", "Logitech", "K120", "Computación"),
    ("Router inalámbrico", "TP-Link", "Archer C6", "Redes"),
    ("Switch de ocho puertos", "TP-Link", "TL-SG108", "Redes"),
    ("Estación de soldadura", "Weller", "WE1010", "Herramientas"),
    (
        "Kit de herramientas electrónicas",
        "iFixit",
        "Essential",
        "Herramientas",
    ),
)

USUARIOS = (
    ("Lucía", "Prado Quispe", "ESTUDIANTE"),
    ("Mateo", "Salazar Lima", "ESTUDIANTE"),
    ("Valentina", "Condori Rojas", "ESTUDIANTE"),
    ("Diego", "Vargas Loza", "ESTUDIANTE"),
    ("Mariana", "Flores Choque", "ESTUDIANTE"),
    ("Andrés", "Mendoza Apaza", "DOCENTE"),
    ("Gabriela", "Miranda Nina", "DOCENTE"),
    ("Joaquín", "Paredes Soliz", "DOCENTE"),
    ("Camila", "Mamani Cruz", "ADMINISTRATIVO"),
    ("Nicolás", "Arias Copa", "ADMINISTRATIVO"),
)

# Equipo, usuario, antigüedad en días, condición de devolución.
MOVIMIENTOS = (
    (1, 1, 5, None),
    (2, 2, 8, Devolucion.BUENO),
    (3, 6, 0, None),
    (4, 7, 4, Devolucion.DANADO),
    (5, 4, 6, None),
    (8, 5, 0, None),
    (9, 9, 3, Devolucion.BUENO),
)

AULAS = (
    (
        "AULA-DEMO-01",
        "Laboratorio de Programación",
        "Bloque de prácticas · Aula 01",
        24,
    ),
    (
        "AULA-DEMO-02",
        "Laboratorio de Redes",
        "Bloque de prácticas · Aula 02",
        20,
    ),
)


def registrar_catalogos(fecha_alta):
    with db.session.begin():
        for codigo, nombre, ubicacion, computadoras in AULAS:
            existente = db.session.scalar(
                db.select(Laboratorio.id).filter_by(codigo=codigo)
            )
            if existente is None:
                db.session.add(
                    Laboratorio(
                        codigo=codigo,
                        nombre=nombre,
                        ubicacion=ubicacion,
                        computadoras=computadoras,
                    )
                )
        categorias = {}
        for nombre, descripcion in CATEGORIAS.items():
            categoria = db.session.scalar(
                db.select(Categoria).filter_by(nombre=nombre)
            )
            if categoria is None:
                categoria = Categoria(nombre=nombre, descripcion=descripcion)
                db.session.add(categoria)
            categorias[nombre] = categoria

        for indice, (nombre, marca, modelo, categoria) in enumerate(
            EQUIPOS, start=1
        ):
            codigo = f"INF-DEMO-{indice:03d}"
            if (
                db.session.scalar(
                    db.select(Equipo.id).filter_by(codigo=codigo)
                )
                is None
            ):
                estado = (
                    Equipo.MANTENIMIENTO
                    if indice in (13, 14)
                    else Equipo.DISPONIBLE
                )
                db.session.add(
                    Equipo(
                        codigo=codigo,
                        nombre=nombre,
                        marca=marca,
                        modelo=modelo,
                        categoria=categorias[categoria],
                        estado=estado,
                        fecha_registro=fecha_alta,
                    )
                )

        for indice, (nombres, apellidos, tipo) in enumerate(USUARIOS, start=1):
            ci = f"DEMO-{indice:03d}"
            if (
                db.session.scalar(db.select(Usuario.id).filter_by(ci=ci))
                is None
            ):
                matricula = (
                    f"MAT-DEMO-{indice:03d}" if tipo == "ESTUDIANTE" else None
                )
                db.session.add(
                    Usuario(
                        ci=ci,
                        nombres=nombres,
                        apellidos=apellidos,
                        correo=f"usuario{indice}@laboratorio.example",
                        tipo_usuario=tipo,
                        matricula=matricula,
                        activo=(indice != 10),
                        fecha_registro=fecha_alta,
                    )
                )


def cargar_demostracion():
    """Carga datos ficticios y conserva los movimientos demo ya registrados."""
    hoy = ahora_local().replace(hour=10, minute=30, second=0, microsecond=0)
    registrar_catalogos(hoy - timedelta(days=45))

    for indice, (equipo, usuario, antiguedad, condicion) in enumerate(
        MOVIMIENTOS,
        start=1,
    ):
        nota = f"Práctica de laboratorio · Demostración {indice:02d}"
        with db.session.begin():
            usuario_id = db.session.scalar(
                db.select(Usuario.id).filter_by(ci=f"DEMO-{usuario:03d}")
            )
            equipo_id = db.session.scalar(
                db.select(Equipo.id).filter_by(codigo=f"INF-DEMO-{equipo:03d}")
            )
            previo = db.session.scalar(
                db.select(Prestamo).filter_by(
                    equipo_id=equipo_id,
                    usuario_id=usuario_id,
                    observaciones=nota,
                )
            )
            prestamo_id = previo.id if previo else None
            fecha_simulada = hoy - timedelta(days=antiguedad)
            fecha_simulada -= timedelta(
                days=max(0, fecha_simulada.weekday() - 4)
            )
            fecha_prestamo = (
                previo.fecha_prestamo if previo else fecha_simulada
            )
            devuelto = previo is not None and previo.devolucion is not None

        if prestamo_id is None:
            prestamo_id = PrestamoService.registrar_prestamo(
                usuario_id,
                equipo_id,
                fecha_prestamo,
                siguiente_dia_habil(fecha_prestamo),
                nota,
                reloj=lambda: fecha_prestamo,
            )
        if condicion and not devuelto:
            observaciones = (
                "El conector de video requiere revisión."
                if condicion == Devolucion.DANADO
                else "Entrega completa, con sus accesorios."
            )
            DevolucionService.registrar_devolucion(
                prestamo_id,
                fecha_prestamo + timedelta(hours=1),
                condicion,
                observaciones,
            )


if __name__ == "__main__":
    with create_app().app_context():
        upgrade()
        cargar_demostracion()
        print("Datos ficticios cargados correctamente.")
