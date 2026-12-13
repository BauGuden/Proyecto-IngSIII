"""Verifica entradas y salidas HTTP de los formularios del laboratorio."""

import re
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest

from config.fechas import ahora_local

USUARIO = {
    "ci": "CI-CAJA",
    "nombres": "María José",
    "apellidos": "D’Ávila-Rojas",
    "correo": "prueba@example.test",
    "tipo_usuario": "ESTUDIANTE",
}
AULA = {
    "codigo": "LAB-CAJA",
    "nombre": "Aula de pruebas",
    "ubicacion": "Bloque de prácticas",
    "computadoras": "24",
}


def primera_opcion(cliente, ruta, campo):
    pagina = cliente.get(ruta).get_data(as_text=True)
    selector = re.search(
        rf'<select id="{campo}"[^>]*>.*?</select>', pagina, re.S
    )
    assert selector is not None
    opcion = re.search(r'<option value="(\d+)"', selector[0])
    assert opcion is not None
    return opcion[1]


@pytest.fixture
def datos_publicos(cliente, enviar):
    assert enviar("/usuarios/nuevo", USUARIO).status_code == 302
    assert (
        enviar("/equipos/categorias/nueva", {"nombre": "Pruebas"}).status_code
        == 302
    )
    categoria = primera_opcion(cliente, "/equipos/nuevo", "categoria_id")
    assert (
        enviar(
            "/equipos/nuevo",
            {
                "codigo": "EQ-CAJA",
                "nombre": "Equipo de pruebas",
                "marca": "Demo",
                "modelo": "1",
                "categoria_id": categoria,
                "estado": "DISPONIBLE",
            },
        ).status_code
        == 302
    )
    assert enviar("/laboratorios/nuevo", AULA).status_code == 302
    return {
        "usuario_id": primera_opcion(
            cliente, "/prestamos/nuevo", "usuario_id"
        ),
        "equipo_id": primera_opcion(cliente, "/prestamos/nuevo", "equipo_id"),
        "laboratorio_id": primera_opcion(
            cliente, "/laboratorios/reservas/nueva", "laboratorio_id"
        ),
    }


def prestamo(datos, inicio, fin):
    return {
        "usuario_id": datos["usuario_id"],
        "equipo_id": datos["equipo_id"],
        "fecha_prestamo": inicio.isoformat(timespec="minutes"),
        "fecha_devolucion_prevista": fin.isoformat(timespec="minutes"),
    }


def reserva(datos, inicio, fin, motivo="Práctica de programación"):
    return {
        "usuario_id": datos["usuario_id"],
        "laboratorio_id": datos["laboratorio_id"],
        "inicio": inicio.isoformat(timespec="minutes"),
        "fin": fin.isoformat(timespec="minutes"),
        "motivo": motivo,
    }


@pytest.mark.parametrize(
    "dias, minutos, mensaje",
    [
        pytest.param(3, 0, None, id="viernes-a-lunes-24-horas"),
        pytest.param(4, 0, None, id="viernes-a-martes-48-horas"),
        pytest.param(4, 1, "48 horas hábiles", id="48-horas-y-un-minuto"),
        pytest.param(2, 0, "de lunes a viernes", id="devuelve-en-domingo"),
        pytest.param(0, 0, "debe ser posterior", id="fechas-iguales"),
        pytest.param(364, 0, "48 horas hábiles", id="prestamo-de-un-anio"),
    ],
)
def test_limites_de_prestamos_de_equipo(
    cliente, enviar, datos_publicos, dias, minutos, mensaje
):
    hoy = ahora_local().replace(hour=10, minute=0, second=0, microsecond=0)
    viernes = hoy + timedelta(days=7 + (4 - hoy.weekday()) % 7)
    fin = viernes + timedelta(days=dias, minutes=minutos)
    respuesta = enviar(
        "/prestamos/nuevo", prestamo(datos_publicos, viernes, fin)
    )
    if mensaje:
        assert respuesta.status_code == 422
        assert mensaje in respuesta.get_data(as_text=True)
        assert "EQ-CAJA" not in cliente.get("/prestamos/").get_data(
            as_text=True
        )
    else:
        assert respuesta.status_code == 302
        assert "EQ-CAJA" in cliente.get(respuesta.location).get_data(
            as_text=True
        )


def test_prestamo_de_equipo_antes_de_hoy(cliente, enviar, datos_publicos):
    hoy = ahora_local()
    ayer = hoy - timedelta(days=1)
    respuesta = enviar("/prestamos/nuevo", prestamo(datos_publicos, ayer, hoy))
    assert respuesta.status_code == 422
    assert "debe ser hoy o posterior" in respuesta.get_data(as_text=True)
    formulario = cliente.get("/prestamos/nuevo").get_data(as_text=True)
    assert f'min="{hoy.date().isoformat()}T00:00"' in formulario


def test_prestamo_de_equipo_que_comienza_en_sabado(enviar, datos_publicos):
    hoy = ahora_local().replace(hour=10, minute=0, second=0, microsecond=0)
    sabado = hoy + timedelta(days=7 + (5 - hoy.weekday()) % 7)
    respuesta = enviar(
        "/prestamos/nuevo",
        prestamo(datos_publicos, sabado, sabado + timedelta(days=2)),
    )
    assert respuesta.status_code == 422
    assert "de lunes a viernes" in respuesta.get_data(as_text=True)


def test_prestamo_de_tres_dias_habiles(enviar, datos_publicos):
    hoy = ahora_local().replace(hour=10, minute=0, second=0, microsecond=0)
    lunes = hoy + timedelta(days=7 + (-hoy.weekday()) % 7)
    respuesta = enviar(
        "/prestamos/nuevo",
        prestamo(datos_publicos, lunes, lunes + timedelta(days=3)),
    )
    assert respuesta.status_code == 422
    assert "48 horas hábiles" in respuesta.get_data(as_text=True)


@pytest.mark.parametrize(
    "duracion, codigo", [(119, 422), (120, 302), (240, 302), (241, 422)]
)
def test_limites_de_reserva(cliente, enviar, datos_publicos, duracion, codigo):
    inicio = ahora_local().replace(
        hour=9, minute=0, second=0, microsecond=0
    ) + timedelta(days=1)
    fin = inicio + timedelta(minutes=duracion)
    respuesta = enviar(
        "/laboratorios/reservas/nueva", reserva(datos_publicos, inicio, fin)
    )
    assert respuesta.status_code == codigo
    if codigo == 302:
        agenda = cliente.get(respuesta.location).get_data(as_text=True)
        assert "Práctica de programación" in agenda
        assert "Aula de pruebas" in agenda
    else:
        assert "entre 2 y 4 horas" in respuesta.get_data(as_text=True)
        agenda = cliente.get("/laboratorios/reservas/").get_data(as_text=True)
        assert "No hay reservas para mostrar" in agenda


@pytest.mark.parametrize(
    "dia, hora, duracion, mensaje",
    [
        (-1, 9, 120, "desde la hora actual"),
        (1, 22, 120, "el mismo día"),
        (1, 9, 0, "debe ser posterior"),
    ],
)
def test_fechas_invalidas_de_reserva(
    enviar, datos_publicos, dia, hora, duracion, mensaje
):
    inicio = ahora_local().replace(
        hour=hora, minute=0, second=0, microsecond=0
    ) + timedelta(days=dia)
    respuesta = enviar(
        "/laboratorios/reservas/nueva",
        reserva(datos_publicos, inicio, inicio + timedelta(minutes=duracion)),
    )
    assert respuesta.status_code == 422
    assert mensaje in respuesta.get_data(as_text=True)


def test_fecha_inexistente_de_reserva(enviar, datos_publicos):
    inicio = ahora_local() + timedelta(days=1)
    datos = reserva(datos_publicos, inicio, inicio + timedelta(hours=2))
    datos["inicio"] = "2027-02-30T10:00"
    respuesta = enviar("/laboratorios/reservas/nueva", datos)
    assert respuesta.status_code == 422
    assert "Indica una fecha y una hora válidas" in respuesta.get_data(
        as_text=True
    )


def test_reserva_solapada_contigua_y_cancelacion(
    cliente, enviar, datos_publicos
):
    ruta = "/laboratorios/reservas/nueva"
    inicio = ahora_local().replace(
        hour=9, minute=0, second=0, microsecond=0
    ) + timedelta(days=1)
    fin = inicio + timedelta(hours=2)
    datos = reserva(datos_publicos, inicio, fin)
    primera = enviar(ruta, datos)
    assert primera.status_code == 302

    choque = enviar(
        ruta,
        reserva(
            datos_publicos,
            inicio + timedelta(hours=1),
            fin + timedelta(hours=1),
        ),
    )
    assert choque.status_code == 422
    assert "ya está reservado" in choque.get_data(as_text=True)

    siguiente = enviar(
        ruta,
        reserva(
            datos_publicos, fin, fin + timedelta(hours=2), "Clase contigua"
        ),
    )
    assert siguiente.status_code == 302
    agenda = cliente.get(primera.location).get_data(as_text=True)
    assert "Clase contigua" in agenda
    cancelar = re.search(
        r'action="(/laboratorios/reservas/\d+/cancelar)"', agenda
    )
    assert cancelar is not None
    assert (
        enviar(cancelar[1], {}, formulario=primera.location).status_code == 302
    )
    historial = cliente.get(
        "/laboratorios/reservas/?vista=historial"
    ).get_data(as_text=True)
    assert "Cancelada" in historial
    assert enviar(ruta, datos).status_code == 302


def test_reserva_por_usuario_inactivo(enviar, datos_publicos):
    usuario = datos_publicos["usuario_id"]
    assert (
        enviar(
            f"/usuarios/{usuario}/estado",
            {"activo": "no"},
            formulario="/usuarios/",
        ).status_code
        == 302
    )
    inicio = ahora_local() + timedelta(days=1)
    respuesta = enviar(
        "/laboratorios/reservas/nueva",
        reserva(datos_publicos, inicio, inicio + timedelta(hours=2)),
        formulario="/usuarios/nuevo",
    )
    assert respuesta.status_code == 422
    assert "registrado y activo" in respuesta.get_data(as_text=True)


def test_reservas_simultaneas_en_un_aula(app, cliente, enviar, datos_publicos):
    segundo = {**USUARIO, "ci": "CI-SEGUNDO", "nombres": "Ana"}
    assert enviar("/usuarios/nuevo", segundo).status_code == 302
    ruta = "/laboratorios/reservas/nueva"
    pagina = cliente.get(ruta).get_data(as_text=True)
    opcion = re.search(r'<option value="(\d+)"\s*>Ana', pagina)
    assert opcion is not None
    ids = [datos_publicos["usuario_id"], opcion[1]]
    inicio = ahora_local().replace(
        hour=9, minute=0, second=0, microsecond=0
    ) + timedelta(days=1)
    datos = reserva(datos_publicos, inicio, inicio + timedelta(hours=2))
    comenzar = Barrier(2, timeout=10)

    def solicitar(usuario_id):
        with app.test_client() as navegador:
            formulario = navegador.get(ruta).get_data(as_text=True)
            token = re.search(r'name="csrf_token" value="([^"]+)"', formulario)
            assert token
            comenzar.wait()
            respuesta = navegador.post(
                ruta,
                data={
                    **datos,
                    "csrf_token": token[1],
                    "usuario_id": usuario_id,
                },
            )
            return respuesta.status_code

    with ThreadPoolExecutor(max_workers=2) as grupo:
        assert sorted(grupo.map(solicitar, ids)) == [302, 422]


def test_nombre_compuesto_con_tildes_y_separadores(cliente, enviar):
    respuesta = enviar("/usuarios/nuevo", USUARIO)
    assert respuesta.status_code == 302
    assert "María José D’Ávila-Rojas" in cliente.get(
        respuesta.location
    ).get_data(as_text=True)


@pytest.mark.parametrize(
    "campo, entrada",
    [
        ("nombres", "Juan3"),
        ("apellidos", "Quispe42"),
        ("nombres", "Ana@"),
        ("apellidos", ""),
    ],
)
def test_nombre_o_apellido_invalido(cliente, enviar, campo, entrada):
    respuesta = enviar("/usuarios/nuevo", {**USUARIO, campo: entrada})
    assert respuesta.status_code == 422
    assert f'id="{campo}-error"' in respuesta.get_data(as_text=True)
    assert "CI-CAJA" not in cliente.get("/usuarios/").get_data(as_text=True)


def test_aula_con_cero_computadoras(enviar):
    respuesta = enviar("/laboratorios/nuevo", {**AULA, "computadoras": "0"})
    assert respuesta.status_code == 422
    assert "número entero positivo" in respuesta.get_data(as_text=True)
