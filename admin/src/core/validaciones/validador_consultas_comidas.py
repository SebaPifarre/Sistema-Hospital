from datetime import datetime, date
from src.core.servicios.resumen_service import ResumenService
resumen_service = ResumenService()
def es_fecha_valida(fecha_str):
    """
    Valida que una cadena de texto represente una fecha con el formato correcto ('YYYY-MM-DD').

    Verifica que la cadena no sea nula o vacía e intenta realizar el parseo 
    mediante el formato de fecha esperado.

    Args:
        fecha_str (str): Cadena de texto que contiene la fecha a validar.

    Raises:
        ValueError: Si la cadena está vacía, es nula o no cumple con el formato 'YYYY-MM-DD'.
    """
    
    if not fecha_str:
        raise ValueError("No se ingreso rango de fecha valido")
    try:
        datetime.strptime(fecha_str, '%Y-%m-%d')
        return
    except ValueError:
        raise ValueError("No se ingreso rango de fecha valido")


def validar_parametros(fecha_desde, fecha_hasta,sector, tipo_comida):
    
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