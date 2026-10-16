from datetime import datetime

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

def validar_parametros(fecha_desde, fecha_hasta, tipo_comida, agrupar_por):
    """
    Valida el conjunto completo de parámetros requeridos para la generación de resúmenes.

    Comprueba la validez y coherencia temporal del rango de fechas (desde y hasta), 
    así como también que el criterio de agrupación y el tipo de comida especificados 
    se encuentren dentro de las opciones permitidas por el sistema.

    Args:
        fecha_desde (str): Fecha de inicio del rango en formato 'YYYY-MM-DD'.
        fecha_hasta (str): Fecha de fin del rango en formato 'YYYY-MM-DD'.
        tipo_comida (str | None): Tipo de comida opcional a filtrar.
        agrupar_por (str): Criterio de agrupación seleccionado.

    Raises:
        ValueError: Si alguna de las fechas es inválida, si el rango es incoherente 
        (fecha_desde posterior a fecha_hasta), o si el criterio de agrupación 
        o tipo de comida no están permitidos.
    """
    
    if not fecha_hasta is None and not fecha_desde is None:
        es_fecha_valida(fecha_desde)
        es_fecha_valida(fecha_hasta)
        if fecha_desde > fecha_hasta:
         raise ValueError("El rango de fecha ingresado es incoherente")
    
    opciones_agrupacion_validas = ['dia', 'semana', 'mes', 'sector', 'tipo_comida']
    opciones_comidas = ['Desayuno', 'Almuerzo', 'Merienda', 'Cena']
    if agrupar_por not in opciones_agrupacion_validas:
        raise ValueError(f"Parámetro para agrupar invalido, Opciones permitidas: {opciones_agrupacion_validas}")
    if tipo_comida and tipo_comida not in opciones_comidas:
        raise ValueError(f"tipo de comida invalido, Opciones permitidas: {opciones_comidas}")