from datetime import timedelta

HORAS_MAXIMAS_EQUIPO = 48
HORAS_MINIMAS_AULA = 2
HORAS_MAXIMAS_AULA = 4


def siguiente_dia_habil(fecha):
    fecha += timedelta(days=1)
    while fecha.weekday() >= 5:
        fecha += timedelta(days=1)
    return fecha


def plazo_calendario_equipo(inicio):
    """Equivalente en horas de calendario a las 48 horas hábiles."""
    plazo = timedelta(hours=HORAS_MAXIMAS_EQUIPO)
    if inicio.weekday() in (3, 4):
        # Si empieza el jueves o el viernes, la ventana cruza el fin de semana.
        plazo += timedelta(days=2)
    return plazo
