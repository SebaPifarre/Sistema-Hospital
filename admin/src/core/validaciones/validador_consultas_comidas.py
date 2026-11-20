from datetime import datetime, date
from src.core.servicios.resumen_service import ResumenService
resumen_service = ResumenService()
def es_fecha_valida(fecha_str):
    """
    Comprueba que el texto represente una fecha válida con formato `AAAA-MM-DD`.

    Args:
        fecha_str (str): Fecha que se validará.

    Returns:
        None: No devuelve valor si la fecha es válida.

    Raises:
        ValueError: Si el valor está vacío o no representa una fecha válida con
            el formato esperado.
    """
    
    if not fecha_str:
        raise ValueError("No se ingreso rango de fecha valido")
    try:
        datetime.strptime(fecha_str, '%Y-%m-%d')
        return
    except ValueError:
        raise ValueError("No se ingreso rango de fecha valido")


def validar_parametros(fecha_desde, fecha_hasta,sector, tipo_comida):
    """Valida el rango de fechas y los filtros opcionales de consulta.

    Si se proporciona una de las fechas, ambas son obligatorias. Las fechas deben
    tener formato `AAAA-MM-DD` y la fecha inicial no puede ser posterior a la final.
    Los valores no vacíos de comida y sector se verifican que existan.

    Args:
        fecha_desde (str | None): Inicio del rango de fechas.
        fecha_hasta (str | None): Fin del rango de fechas.
        sector (int | None): ID o nombre del sector, si se filtra.
        tipo_comida (int | None): ID o nombre del tipo de comida, si se filtra.

    Returns:
        None: No devuelve valor si todos los parámetros son válidos.

    Raises:
        ValueError: Si el formato o el orden de fechas es inválido, falta un
            extremo del rango, el tipo de comida no existe o el sector no es válido.
    """
    
    if fecha_desde:
            es_fecha_valida(fecha_desde)
    
    if fecha_hasta:
            es_fecha_valida(fecha_hasta)
    
    if bool(fecha_desde) != bool(fecha_hasta):
            raise ValueError("Debe indicar ambas fechas del rango.")
    
    if fecha_desde and fecha_hasta and fecha_desde > fecha_hasta:
            raise ValueError("El rango de fecha ingresado es incoherente.")
    
    if (tipo_comida and not resumen_service.existe_comida(tipo_comida) ):
        raise ValueError(f"El tipo de comida ingresado no es valido");
    if (sector and not resumen_service.existe_sector(sector)):
        raise ValueError(f"El sector ingresado no existe o no es valido");
