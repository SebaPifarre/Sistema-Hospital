from datetime import date
from src.core.utils.hora_local import hoy_local


'''Validar el cuerpo de POST /api/resident-lunches:
    - fecha_inicio obligatoria y fecha_fin opcional, en formato ISO (aaaa-mm-dd).
    - que no haya fechas pasadas y que el rango sea válido.
    - excluir: lista opcional de ids de personas.

Solo valida la forma de los datos. Que los ids de excluir sean residentes
activos lo chequea el servicio, porque necesita la base.
'''


def _parsear_fecha(valor, campo: str, errores: list[str]) -> date | None:
    """Convierte un string ISO (aaaa-mm-dd) a date. Si falla, guarda el error."""

    if not isinstance(valor, str):
        errores.append(f"{campo} es obligatoria (formato aaaa-mm-dd).")
        return None

    try:
        return date.fromisoformat(valor)
    except ValueError:
        errores.append(f"{campo} es inválida (formato aaaa-mm-dd).")
        return None


def _validar_fechas(datos: dict, errores: list[str]) -> tuple[date | None, date | None]:
    """Valida el rango de fechas. Si no viene fecha_fin, se usa fecha_inicio."""

    inicio = _parsear_fecha(datos.get("fecha_inicio"), "La fecha de inicio", errores)

    if datos.get("fecha_fin") is None:
        fin = inicio
    else:
        fin = _parsear_fecha(datos.get("fecha_fin"), "La fecha de fin", errores)

    if inicio is not None and inicio < hoy_local():
        errores.append("No se pueden generar almuerzos para fechas pasadas.")

    if inicio is not None and fin is not None and inicio > fin:
        errores.append("La fecha de inicio no puede ser posterior a la fecha de fin.")

    return inicio, fin


def _validar_excluir(datos: dict, errores: list[str]) -> set[int]:
    """Valida la lista de personas a excluir. Los ids repetidos cuentan una sola vez."""

    excluir = datos.get("excluir", [])

    if excluir is None:
        return set()

    if not isinstance(excluir, list):
        errores.append("excluir debe ser una lista.")
        return set()

    # type(...) is not int para que no se acepten booleanos (True es int en Python).
    if any(type(id_persona) is not int or id_persona <= 0 for id_persona in excluir):
        errores.append("excluir solo puede contener identificadores de persona válidos.")
        return set()

    return set(excluir)


def validar_generacion(datos) -> dict:
    """
    Valida el cuerpo de la generación de almuerzos de residentes.

    Args:
        datos (dict | None): Cuerpo JSON de la petición.

    Returns:
        dict: {"inicio": date, "fin": date, "excluir": set[int]}

    Raises:
        ValueError: Con todos los errores encontrados.
    """

    if not isinstance(datos, dict):
        raise ValueError("El cuerpo debe ser un objeto JSON.")

    errores = []
    inicio, fin = _validar_fechas(datos, errores)
    excluir = _validar_excluir(datos, errores)

    if errores:
        raise ValueError("; ".join(errores))

    return {"inicio": inicio, "fin": fin, "excluir": excluir}
