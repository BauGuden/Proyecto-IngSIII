from datetime import datetime
from zoneinfo import ZoneInfo

DIAS = (
    "lunes",
    "martes",
    "miércoles",
    "jueves",
    "viernes",
    "sábado",
    "domingo",
)
MESES = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)
ZONA_LABORATORIO = ZoneInfo("America/La_Paz")


def ahora_local():
    """Fecha y hora civil del laboratorio, sin desplazamiento UTC."""
    return datetime.now(ZONA_LABORATORIO).replace(tzinfo=None)
