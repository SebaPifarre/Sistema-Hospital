from datetime import date
from src.core.servicios.servicio_autorizacion import ServicioAutorizacion
from flask import Blueprint, jsonify, request
from src.web.api.auth import requiere_permiso_api
from werkzeug.exceptions import BadRequest
from src.core.validaciones.validador_autorizacion_pedidos import validar_rango_fechas, validar_estado_pedido
from src.core.validaciones.utils import NUMERO_MAXIMO_POSTGRE


bp = Blueprint("api_fechas_autorizacion", __name__, url_prefix="/authorization-dates")
servicio = ServicioAutorizacion()

@bp.get("/")
@requiere_permiso_api("autorizacion_index")
def listar_fechas_con_pedidos():
    """
    GET /api/authorization-dates/: lista las fechas de un rango que tienen pedidos.

    Requiere el permiso autorizacion_index. Se usa para marcar en el calendario
    los días con datos y navegar solo entre ellos.

    Query params:
        fecha_inicio (str): Primera fecha del rango, AAAA-MM-DD.
        fecha_fin (str): Última fecha del rango, AAAA-MM-DD.
        sector (int, opcional): Id del sector a filtrar.
        estado (str, opcional): confirmado, autorizado o rechazado.

    Returns:
        Response: JSON con las fechas que tienen pedidos y la cantidad de pedidos
            pendientes, autorizados y rechazados de cada una (200).

    Raises:
        BadRequest: Si falta el rango, alguna fecha no tiene formato AAAA-MM-DD, el inicio
            es posterior al fin, el sector no es un id numérico o el estado no es válido (400).
    """
    inicio, fin, criterios = get_config_fechas()
    fechas = servicio.fechas_con_pedidos(inicio, fin, criterios)
    return jsonify(data=fechas), 200


# METODOS

def get_config_fechas():
    """
    Lee de la URL el rango de fechas y los filtros del calendario.

    Returns:
        tupla: (inicio, fin, criterios): las dos fechas del rango y los filtros
            "sector" y "estado" (None si no vinieron).

    Raises:
        BadRequest: Si alguna fecha o filtro no es válido.
    """
    inicio = leer_fecha("fecha_inicio")
    fin = leer_fecha("fecha_fin")
    validar_rango_fechas(inicio, fin)

    criterios = {
        "sector": leer_id("sector"),
        "estado": request.args.get("estado", "").strip() or None,   # vacio cuenta como que no vino
    }
    validar_estado_pedido(criterios["estado"])

    return inicio, fin, criterios

def leer_fecha(nombre):
    """
    Lee una fecha de la URL.

    Args:
        nombre (str): Nombre del parámetro en la URL.

    Returns:
        date | None: La fecha leída, o None si el parámetro no vino o está vacío.

    Raises:
        BadRequest: Si no tiene el formato AAAA-MM-DD.
    """
    valor = request.args.get(nombre, "").strip()
    if (valor == ""):
        return None
    try:
        return date.fromisoformat(valor)
    except ValueError:
        raise BadRequest(f"{nombre} tiene que tener el formato AAAA-MM-DD")

def leer_id(nombre):
    """
    Lee un filtro de la URL que tiene que ser un id.

    Args:
        nombre (str): Nombre del parámetro en la URL.

    Returns:
        int | None: El id leído, o None si el parámetro no vino o está vacío.

    Raises:
        BadRequest: Si no es un número entero positivo que entre en un INTEGER de Postgres.
    """
    valor = request.args.get(nombre, "").strip()
    if (valor == ""):
        return None
    if (not (valor.isascii() and valor.isdigit()) or not (0 < int(valor) <= NUMERO_MAXIMO_POSTGRE)):
        raise BadRequest(f"El filtro {nombre} tiene que ser un id numerico valido")
    return int(valor)