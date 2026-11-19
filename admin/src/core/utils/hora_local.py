"""
Hora local del hospital.

El servidor puede correr con otra zona horaria (en Docker suele ser UTC), pero el hospital trabaja en
hora argentina: "hoy" es el día de Buenos Aires y las horas que se muestran son las de allá. Todo lo
que depende de "hoy" o de una hora (fecha de las entregas, día de retiro, anular el mismo día) pasa
por acá en lugar de usar date.today() o datetime.now(), que dependen de la zona del servidor.
"""
from datetime import date, datetime
from zoneinfo import ZoneInfo

NOMBRE_ZONA_LOCAL = "America/Argentina/Buenos_Aires"
ZONA_LOCAL = ZoneInfo(NOMBRE_ZONA_LOCAL)


def ahora_local() -> datetime:
    """
    Devuelve el momento actual en hora local.

    Returns:
        datetime: Fecha y hora actuales de Buenos Aires, con zona horaria.
    """
    return datetime.now(ZONA_LOCAL)


def hoy_local() -> date:
    """
    Devuelve la fecha de hoy según la hora local.

    Returns:
        date: El día de hoy en Buenos Aires.
    """
    return ahora_local().date()


def a_hora_local(momento: datetime) -> datetime:
    """
    Pasa un momento guardado en la base a hora local.

    Args:
        momento (datetime): Fecha y hora con zona horaria (así las guarda la base). Si viene sin
            zona se toma como hora local.

    Returns:
        datetime: El mismo momento, expresado en hora local.
    """
    if momento.tzinfo is None:
        return momento.replace(tzinfo=ZONA_LOCAL)
    return momento.astimezone(ZONA_LOCAL)
