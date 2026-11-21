#from src.core.servicios.servicio_sectores import ServicioSector as servicio
from datetime import date, datetime
from src.core.utils.hora_local import hoy_local

'''Validar:
    - si están todos los datos  // -> estructura y tipos de datos para la creación de un pedido
    - si son del tipo correcto  // -^
    - periodicidad
    - fechas
    - estructura de solicitudes.

'''

FORMATO_FECHA = "%d-%m-%Y"
PERIOCIDADES_VALIDAS = {"diaria", "semanal", "mensual"}
COMIDAS = {"desayuno", "almuerzo", "merienda", "cena"}


def _parsear_fecha(valor, campo: str, errores: list[str]) -> date | None: # Retorna o date O None.
    # Convierte un string dd-mm-aaaa a date. Si falla, guarda el error.
    try:
        return datetime.strptime(valor, FORMATO_FECHA).date()
    
    except (ValueError, TypeError):
        errores.append(f"{campo} inválida (formato dd-mm-aaaa).")
        return None
    
    
def _validar_fechas(payload: dict, errores: list[str]) -> tuple[date | None, date | None]:
    inicio = _parsear_fecha(payload.get("fecha_inicio"), "Fecha de inicio", errores)

    # fecha fin es opcional.
    valor_fin = payload.get("fecha_fin")

    # Si no se proporciona fecha_fin, usamos fecha_inicio.
    if valor_fin is None:
        fin = inicio
    else:
        fin = _parsear_fecha(
            valor_fin,
            "Fecha de fin",
            errores
        )

    if inicio is not None:
        if inicio < hoy_local():
            errores.append(
                "La fecha de inicio no puede ser anterior a la fecha actual."
            )

   
    if inicio is not None and fin is not None:
        if inicio > fin: # Si tengo las dos fechas, me fijo que estén bien.
            errores.append("La fecha de inicio no puede ser posterior a la fecha de fin.")


    return inicio, fin # Para normalizar, no imp cómo me lleguen los datos, yo retorno siempre el mismo formato.


def _validar_fechas_excluidas(payload: dict, inicio: date | None,
                             fin: date | None, errores: list[str]) -> set[date]:

    fechas = payload.get("fechas_excluidas", [])

    if not isinstance(fechas, list):
        errores.append("Las fechas excluidas deben ser una lista.")
        return set()

    fechas_ok = set()

    for valor in fechas:

        fecha = _parsear_fecha(valor, "Fecha excluida", errores)

        if fecha is None:
            continue

        if inicio is not None and fin is not None:
            if not inicio <= fecha <= fin:
                errores.append(
                    f"La fecha excluida {valor} está fuera del período seleccionado."
                )
                continue

        if fecha in fechas_ok:
            errores.append(f"La fecha {valor} está excluida más de una vez.")
            continue

        fechas_ok.add(fecha)

    if inicio is not None and fin is not None and inicio <= fin:
        cantidad_dias = (fin - inicio).days + 1

        if len(fechas_ok) == cantidad_dias:
            errores.append("No se pueden excluir todos los días del período.")

    return fechas_ok

def _validad_periodicidad(payload: dict, errores: list[str]) -> str | None:
    periodicidad = payload.get("periodicidad")
    if periodicidad not in PERIOCIDADES_VALIDAS: # esto cubre tanto el caso en el que falta o el valor es incorrecto, pues .get() devuelve None si la clave no existe.
        errores.append("Periodicidad inválida. Debe ser diaria, semanal o mensual.")
        return None

    return periodicidad


# payload: dict es el diccionario que contiene los datos enviados por el cliente.
def _validar_solicitudes(payload: dict, errores: list[str]) -> list[dict]:
    # Cuando el jds crea un pedido, debe enviar las personas que van a recibir cada comida.
    lista_solicitudes_ok = []
    combinaciones_vistas = set() # Para dsp ver que no repita combinaciones de id_personal + tipo_comida.
    
    for comida in COMIDAS:

        # Se usa un f-string, que es una forma de construir un string incorporando el valor de una variable.
        clave = f"personas_{comida}" # Ejemplo: personas_desayuno

        personas = payload.get(clave, []) # Obtenemos a las personas correspondientes a esa comida. Valor x default -> []

        if not isinstance(personas, list):
            errores.append(
                f"{clave} debe ser una lista."
            )
            continue


        for id_personal in personas:
            if type(id_personal) is not int or id_personal <= 0:
                errores.append(
                    f"{clave}: identificador de persona inválido."
                )
                continue

            combinacion = (id_personal, comida)

            if combinacion in combinaciones_vistas:
                errores.append(
                    f"La persona {id_personal} está repetida en la comida {comida}."
                )
                continue

            combinaciones_vistas.add(combinacion)

            lista_solicitudes_ok.append({
                "id_personal": id_personal,
                "tipo_comida": comida
            })

    if not lista_solicitudes_ok:
        errores.append(
            "El pedido debe contener al menos una persona en alguna comida."
        )

    return lista_solicitudes_ok


# payload es un diccionario que contiene los datos del pedido a crear. Es el cuerpo de lapetición HTTP (lo que se manda en el POST).
# Recibo el json ya convertido a diccionario.
def validar_datos_pedido(payload: dict):

    if not isinstance(payload, dict):   
        raise ValueError("El cuerpo debe ser un objeto JSON") # Ret none si elcuerpo del json no es válido.

    errores = []
    periodicidad = _validad_periodicidad(payload, errores)
    inicio, fin = _validar_fechas(payload, errores)

    fechas_excluidas = _validar_fechas_excluidas(
        payload, inicio, fin, errores
    )



    solicitudes = _validar_solicitudes(payload, errores)

    if errores:
        raise ValueError(";".join(errores))
    
    return {
        "periodicidad": periodicidad,   
        "fecha_inicio": inicio,          
        "fecha_fin": fin,                # date (igual a inicio si no vino)
        "solicitudes": solicitudes,      # [{"id_personal": 12, "tipo_comida": "almuerzo"}, ...]
        "fechas_excluidas": fechas_excluidas,  

    }

    