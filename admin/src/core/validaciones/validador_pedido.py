#from src.core.servicios.servicio_sectores import ServicioSector as servicio
from datetime import date, datetime

'''
Validar:
    - si están todos los datos  // -> estructura y tipos de datos para la creación de un pedido
    - si son del tipo correcto  // -^
    - periodicidad
    - fechas
    - estructura de solicitudes.
'''


FORMATO_FECHA = "%d-%m-%Y"
PERIOCIDADES_VALIDAS = {"diaria", "semanal", "mensual"}
COMIDAS = {"desayuno", "almuerzo", "merienda", "cena"}


def _parsear_fecha(valor, campo: str, errores: list[str]) -> date | None:
    """Convierte un string dd-mm-aaaa a date. Si falla, guarda el error."""
    try:
        return datetime.strptime(valor, FORMATO_FECHA).date()
    except (ValueError, TypeError):
        errores.append(f"{campo} inválida (formato dd-mm-aaaa).")
        return None
    
    
def _validar_fechas(payload: dict, errores: list[str]) -> tuple[date | None, date | None]:
    inicio = _parsear_fecha(payload.get("fecha_inicio"), "Fecha de inicio", errores)

    # fecha fin es opcional.
    valor_fin = payload.get("fecha_fin")
    fin = _parsear_fecha(valor_fin, "Fecha de fin", errores)



    if ((inicio and fin) and inicio > fin): # Si tengo las dos fechas, me fijo que estén bien.
        errores.append("La fecha de inicio no puede ser posterior a la fecha de fin.")

    return inicio, fin # Para normalizar, no imp cómo me lleguen los datos, yo retorno siempre el mismo formato.


def _validad_periodicidad(payload: dict, errores: list[str]) -> str | None:
    periodicidad = payload.get("periodicidad")
    if periodicidad not in PERIOCIDADES_VALIDAS: # esto cubre tanto el caso en el que falta o el valor es incorrecto, pues .get() devuelve None si la clave no existe.
        errores.append("Periodicidad inválida. Debe ser diaria, semanal o mensual.")
        return None

    return periodicidad


def _validar_solicitudes(payload: dict, errores: list[str]) -> list[dict]:
    solicitudes = payload.get("solicitudes")

    if not isinstance(solicitudes, dict) or not solicitudes: 
        errores.append("Las solicitudes son obligatorias y debe ser un objeto JSON.")
        return {}
    
    lista_solicitudes_ok = {}
    combinaciones_vistas = set() # Para dsp ver que no repita combinaciones de id_personal + tipo_comida.
    for i, soli in enumerate(solicitudes):
        if not isinstance(soli, dict):
            errores.append(f"Solicitud {i} debe ser un objeto.")
            continue

        id_personal = soli.get("id_personal")
        comida = soli.tipo_comida.tipo # Accedo a través de la relationship.
        valida = True

        if not isinstance(id_personal, int):
            errores.append(f"Solicitud {i}: id_personal inválido.")
            valida = False
        if comida not in COMIDAS:
            errores.append(f"Solicitud {i}: tipo_comida inválido.")
            valida = False
        if not valida:
            continue # Para saltearme lo que me queda de este for y seguir con el sig.
        
        clave = (id_personal, comida)
        if clave in combinaciones_vistas:
            errores.append(f"Solicitud {i}: combinación de id_personal y tipo_comida repetida.")
            continue

        vistas.add(clave)
        lista_solicitudes_ok.append(soli) # Guardo la solicitud que pasó todas las validaciones.

    return lista_solicitudes_ok


# payload es un diccionario que contiene los datos del pedido a crear. Es el cuerpo de lapetición HTTP (lo que se manda en el POST).
# Recibo el json ya convertido a diccionario.
def validar_crear_pedido(payload: dict):

    if not isinstance(payload, dict):   
        return {}, ["El cuerpo debe ser un objeto JSON"] # Ret none si elcuerpo del json no es válido.

    errores: list[str] = []
    periodicidad = _validad_periodicidad(payload, errores)
    inicio, fin = _validar_fechas(payload, errores)
    solicitudes = _validar_solicitudes(payload, errores)

    if errores:
        raise Error(f"Errores de validación: {errores}")
    
    return {
        "periodicidad": periodicidad,   
        "fecha_inicio": inicio,          
        "fecha_fin": fin,                # date (igual a inicio si no vino)
        "solicitudes": solicitudes,      # [{"id_personal": 12, "tipo_comida": "almuerzo"}, ...]
    }
