from datetime import datetime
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

def validar_parametros(fecha_desde, fecha_hasta, tipo_comida, agrupar_por,tipo_menu, condicion,sector, estado=None):
    """
    Valida el rango de fechas, el agrupamiento y los filtros de catálogo del resumen.

    Las fechas son opcionales, pero deben proporcionarse juntas. Si se indican,
    deben tener formato `AAAA-MM-DD` y la fecha inicial no puede ser posterior a
    la final.

    Args:
        fecha_desde (str | None): Inicio del rango de retiro.
        fecha_hasta (str | None): Fin del rango de retiro.
        tipo_comida (int | str | None): ID o nombre del tipo de comida.
        agrupar_por (str): Criterio: `dia`, `semana`, `mes`, `sector`,
            `tipo_comida`, `tipo_menu` o `tipo_solicitud`.
        tipo_menu (int | str | None): ID o nombre del menú.
        condicion (str | None): Condición recibida por la función.
        sector (int | str | None): ID o nombre del sector.

    Returns:
        None: No devuelve valor si los parámetros validados son correctos.

    Raises:
        ValueError: Si una fecha no es válida, falta uno de los extremos, el rango
            está invertido, el criterio de agrupación no está permitido, o el tipo
            de comida, menú o sector no existe.
    """
    
    if fecha_desde:
            es_fecha_valida(fecha_desde)
    
    if fecha_hasta:
            es_fecha_valida(fecha_hasta)
    
    if bool(fecha_desde) != bool(fecha_hasta):
            raise ValueError("Debe indicar ambas fechas del rango.")
    
    if fecha_desde and fecha_hasta and fecha_desde > fecha_hasta:
            raise ValueError("El rango de fecha ingresado es incoherente.")
    
    opciones_agrupacion_validas = ['dia', 'semana', 'mes', 'sector', 'tipo_comida', 'tipo_menu', 'tipo_solicitud']
    opciones_condicion_validas = ['regulares', 'excepciones','residentes' ,'todas']
    if agrupar_por not in opciones_agrupacion_validas:
        raise ValueError(f"Parámetro para agrupar invalido, Opciones permitidas: {opciones_agrupacion_validas}")
    if (tipo_comida and not resumen_service.existe_comida(tipo_comida) ):
        raise ValueError(f"El tipo de comida ingresado no es valido");
    if (sector and not resumen_service.existe_sector(sector)):
        raise ValueError(f"El sector ingresado no existe o no es valido");
    if (tipo_menu and not resumen_service.existe_menu(tipo_menu)):
        raise ValueError(f"El menu ingresado no existe o no es valido");
    if condicion not in opciones_condicion_validas:
         raise ValueError(f"La condicion de la solicitud no es valida")
    if estado and estado not in ('confirmado', 'autorizado', 'rechazado'):
         raise ValueError("El estado de la solicitud debe ser confirmado, autorizado o rechazado.")


def validar_periodo_evolucion(periodo_por):
    """Valida el tamaño temporal del eje X de la evolución."""
    opciones_validas = ['dia', 'semana', 'mes']
    if periodo_por not in opciones_validas:
        raise ValueError(f"Parámetro de período inválido. Opciones permitidas: {opciones_validas}")
