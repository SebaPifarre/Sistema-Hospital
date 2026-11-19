import math
from flask import Blueprint, request, jsonify
from sqlalchemy import select
from werkzeug.exceptions import BadRequest
from src.core.database import db
from src.core.utils.hora_local import a_hora_local
from src.core.modelos.servicios_related.entregas import Entrega
from src.core.servicios.service_configuraciones import ConfiguracionesService
from src.core.servicios.consultas_comidas_service import ComidasService
from src.core.modelos.schema.consulta_comida import PaginatedComidasSchema
from src.core.validaciones.validador_consultas_comidas import validar_parametros
from src.web.api.auth import requiere_permiso_api
from src.web.api.consultas_comidas import formatear_comida

bp = Blueprint("api_meal_requests", __name__, url_prefix="/meal-requests")

ESTADOS_VALIDOS = ("confirmado", "autorizado", "rechazado")

paginacion = ConfiguracionesService()
servicio = ComidasService()


def leer_estados():
    """
    Lee el parámetro estado de la consulta.

    Acepta 'todos' (el valor por defecto) o uno o más estados separados por coma,
    por ejemplo 'autorizado' o 'confirmado,rechazado'.

    Returns:
        tuple[str] | None: Los estados pedidos, o None si se piden todos.

    Raises:
        BadRequest: Si algún estado no existe.
    """
    texto = request.args.get("estado", "todos").strip().lower()
    if texto in ("", "todos"):
        return None
    estados = tuple(e.strip() for e in texto.split(",") if e.strip())
    invalidos = [e for e in estados if e not in ESTADOS_VALIDOS]
    if invalidos or not estados:
        raise BadRequest(
            f"Estado inválido: {', '.join(invalidos) or texto}. Los válidos son: "
            f"{', '.join(ESTADOS_VALIDOS)} o todos."
        )
    return estados


def agregar_momento_de_entrega(comidas):
    """
    Suma a cada comida entregada el momento en que se entregó (entregada_en).

    Lo piden las entregas de una vez, con una sola consulta, para que el kiosco pueda decir
    «ya retiró su almuerzo hoy a las 12:20». Las que no se entregaron llevan None.

    Args:
        comidas (list[tuple[dict, Solicitud]]): Cada comida ya formateada, con su solicitud.

    Returns:
        list[dict]: Las comidas, con la clave entregada_en agregada.
    """
    ids = {solicitud.id_entrega for _, solicitud in comidas if solicitud.id_entrega is not None}
    momentos = {}
    if ids:
        momentos = dict(db.session.execute(select(Entrega.id, Entrega.created_at).where(Entrega.id.in_(ids))).all())
    for item, solicitud in comidas:
        momento = momentos.get(solicitud.id_entrega)
        item["entregada_en"] = a_hora_local(momento).isoformat() if momento else None
    return [item for item, _ in comidas]


@bp.get("/")
@requiere_permiso_api("comida_show")
def consultar_solicitudes():
    """
    Obtiene un listado paginado de solicitudes de comida, en el estado que se pida.

    Es la versión general de GET /authorized-meals: acepta los mismos filtros (fecha_desde y
    fecha_hasta, dni, nya, sector, tipo_comida y pagina) y suma estado (autorizado, confirmado,
    rechazado o todos, que es el valor por defecto). Cada comida lleva su estado real, así el
    Sector Comedor puede distinguir una comida rechazada de una pendiente de autorización o
    de una que nunca se pidió (la que no aparece). Hay que mandar al menos un filtro.

    Returns:
        Response: Respuesta JSON con la estructura paginada de comidas (200) o un mensaje de
        error (400).
    """
    por_pagina = paginacion.obtener_paginacion().elementos_por_pagina
    estados = leer_estados()
    fecha_desde = request.args.get("fecha_desde")
    fecha_hasta = request.args.get("fecha_hasta")
    dni = request.args.get("dni", type=int)
    nya = request.args.get("nya")
    sector = request.args.get("sector", type=int)
    tipo_comida = request.args.get("tipo_comida", type=int)
    pagina = max(request.args.get("pagina", 1, type=int), 1)

    if not any([fecha_desde, fecha_hasta, dni, nya, sector, tipo_comida]):
        raise BadRequest("Debe proporcionar al menos un filtro de búsqueda para evitar sobrecargar el sistema.")
    try:
        validar_parametros(fecha_desde, fecha_hasta, sector, tipo_comida)
    except ValueError as error:
        raise BadRequest(str(error))

    resultados, total = servicio.buscar_solicitudes(
        estados, fecha_desde, fecha_hasta, dni, nya, sector, tipo_comida, pagina, por_pagina
    )
    salida = {
        "total_registros": total,
        "pagina_actual": pagina,
        "por_pagina": por_pagina,
        "total_paginas": max(math.ceil(total / por_pagina), 1),
        "comidas": agregar_momento_de_entrega(
            [(formatear_comida(solicitud, personal), solicitud) for solicitud, personal in resultados]
        ),
    }
    return jsonify(PaginatedComidasSchema().dump(salida)), 200
