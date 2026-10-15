from datetime import datetime

def es_fecha_valida(fecha_str):
    if not fecha_str:
        raise ValueError("No se ingreso rango de fecha valido")
    try:
        datetime.strptime(fecha_str, '%Y-%m-%d')
        return
    except ValueError:
        raise ValueError("No se ingreso rango de fecha valido")

def validar_parametros(fecha_desde, fecha_hasta, tipo_comida, agrupar_por):
    es_fecha_valida(fecha_desde)
    es_fecha_valida(fecha_hasta)

    if fecha_desde > fecha_hasta:
        raise ValueError("El rango de fecha ingresado es incoherente")
    
    opciones_agrupacion_validas = ['dia', 'semana', 'mes', 'sector', 'tipo_comida']
    if agrupar_por not in opciones_agrupacion_validas:
        raise ValueError(f"Parámetro para agrupar invalido, Opciones permitidas: {opciones_agrupacion_validas}")
    opciones_comidas = ['desayuno', 'almuerzo', 'merienda', 'cena']
    if tipo_comida and tipo_comida not in opciones_comidas:
        raise ValueError(f"tipo de comida invalido, Opciones permitidas: {opciones_agrupacion_validas}")