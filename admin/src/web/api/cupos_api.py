from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.servicios.servicio_cupos import ServicioCupo as servicio
from src.core.validaciones.validador_cupo import * 
from src.core.validaciones.utils import validar_JSON, NUMERO_MAXIMO_POSTGRE
from src.web.api.auth import requiere_permiso_api
from flask import Blueprint, request, jsonify, g
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import BadRequest

bp = Blueprint("cupos", __name__, url_prefix="/quotas")

@bp.get("/")
@requiere_permiso_api("cupo_index")
def get_cupos():
    """
    GET /api/quotas/: lista los cupos con filtros, orden y paginación.

    Requiere el permiso cupo_index. Si lo pide un Jefe de Servicio, solo
    recibe los cupos de el.

    Query params:
        sector (int, opcional): Id del sector a filtrar.
        comida (int, opcional): Id del tipo de comida a filtrar.
        sentido (str, opcional): "asc" (por defecto) o "desc"; ordena por nombre del sector.
        pagina (int, opcional): Página pedida, por defecto 1.

    Returns:
        Response: JSON con los cupos de la página, la página devuelta, la cantidad
            de páginas y el total de resultados (200).

    Raises:
        BadRequest: Si sector o comida no son ids numéricos válidos (400).
        Forbidden: Si un Jefe de Servicio no tiene sector o pide el de otro (403).
    """
    criterios, sentido, pagina, por_pagina = get_config()
    validar_sector_del_jefe(g.usuario, criterios["sector"])
    if (es_jefe_de_servicio(g.usuario)):
        criterios["sector"] = g.usuario.sector_id
    pagina, cupos, total, paginas = servicio.buscar_cupos(criterios, sentido=sentido, pagina=pagina, por_pagina=por_pagina)
    return jsonify(data=[cupo.to_dict() for cupo in cupos], pagina=pagina, paginas=paginas, por_pagina=por_pagina, total=total), 200 

@bp.get("/<int:id_cupo>")
@requiere_permiso_api("cupo_show")
def get_cupo(id_cupo):
    """
    GET /api/quotas/<id_cupo>: obtiene un cupo.

    Requiere el permiso cupo_show. Un Jefe de Servicio solo puede ver
    los cupos de su propio sector.

    
    Args:
        id_cupo (int): Id del cupo que se busca.

    Returns:
        Response: JSON con los datos del cupo (200).

    Raises:
        NotFound: Si el cupo no existe o fue eliminado (404).
        Forbidden: Si un Jefe de Servicio pide un cupo de otro sector (403).
    """
    validar_cupo_existente(id_cupo)
    cupo = servicio.get_cupo_by_id(id_cupo)
    validar_sector_del_jefe(g.usuario, cupo.id_sector)
    return jsonify(data=cupo.to_dict()), 200

@bp.post("/")
@requiere_permiso_api("cupo_new")
def crear_cupo():
    """
    POST /api/quotas/: crea un cupo para un sector especifico y tipo de comida.

    Requiere el permiso cupo_new. Si quiero agregar uno que se habia eliminado,
    para que no haya conflicto lo restauro y le cargo la nueva cant

    Body JSON:
        id_sector (int): Sector activo al que pertenece el cupo.
        id_tipo_comida (int): Desayuno, almuerzo, merienda o cena.
        cantidad (int): Cantidad de comensales, mayor a cero y menor a 10000.

    Returns:
        Response: JSON con el cupo creado (201).

    Raises:
        BadRequest: Si el body no es un JSON válido, si falta algún campo o no es
            válido, si el sector no existe o está inactivo, o si el tipo de comida no existe (400).
        Conflict: Si ya hay un cupo para ese sector y tipo de comida (no eliminado) (409).
    """
    datos = reqbody()
    validar_JSON(datos)
    validar_datos_cupo(datos)
    sec, comida, cant = separar(datos)
    validar_sector_existente_y_activo(sec)
    validar_tipo_comida_existente(comida)
    validar_cupo_repetido(sec, comida)
    cupo_nuevo = servicio.create_cupo(sec, comida, cant)

    return jsonify(data=cupo_nuevo.to_dict()), 201

@bp.put("/<int:id_cupo>")
@requiere_permiso_api("cupo_update")
def modificar_cupo(id_cupo):
    """
    PUT /api/quotas/<id_cupo>: modifica un cupo.

    Requiere el permiso cupo_update. El cambio
    solo afecta a los pedidos que se registren después.

    Args:
        id_cupo (int): Id del cupo a modificar.

    Body JSON:
        Los campos: id_sector, id_tipo_comida y cantidad.

    Returns:
        Response: JSON con el cupo actualizado (200).

    Raises:
        NotFound: Si el cupo no existe o fue eliminado (404).
        BadRequest: Si el body no es válido, si el sector no existe o está inactivo,
            o si el tipo de comida no existe (400).
        Conflict: Si ya hay otro cupo para ese sector y tipo de comida (409).
    """
    validar_cupo_existente(id_cupo)
    datos = reqbody()
    validar_JSON(datos)
    validar_datos_cupo(datos)
    sec, comida, cant = separar(datos)
    validar_sector_existente_y_activo(sec)
    validar_tipo_comida_existente(comida)
    validar_cupo_repetido(sec, comida, id_cupo)

    cupo_cambiado = servicio.modify_cupo(id_cupo, sec, comida, cant)
    
    return jsonify(data=cupo_cambiado.to_dict()), 200

@bp.get("/by-sector")
@requiere_permiso_api("cupo_index")
def get_cupos_by_sector():
    if (es_jefe_de_servicio(g.usuario)):
        raise Forbidden("Un Jefe de Servicio no tiene permiso para asignar cupos")

    nombre = request.args.get("nombre", "").strip() or None
    sentido = request.args.get("sentido", "asc")
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    por_pagina = Paginacion_Service().obtener_paginacion().elementos_por_pagina

    pagina, sectores, cupos, total, paginas = servicio.buscar_cupos_por_sector(nombre, sentido, pagina, por_pagina)
    tipos = servicio_comida.get_all_tipos_de_comida()

    data=[]
    for sector in sectores:
        fila = [];
        for tipo in tipos:
            cupo = cupos.get((sector.id, tipo.id))
            fila.append({
                "id_tipo_comida": tipo.id,
                "comida": tipo.tipo,
                "id_cupo": cupo.id if cupo else None,
                "cantidad": cupo.cantidad_de_comensales if cupo else None,
            });
        data.append({"id_sector": sector.id, "sector": sector.nombre, "cupos": fila})

    return jsonify(data=data, pagina=pagina, paginas=paginas, total=total, por_pagina=por_pagina), 200

"""
@bp.delete("/<int:id_cupo>")
@requiere_permiso_api("cupo_destroy")
def borrar_cupo(id_cupo):
    
    DELETE /api/quotas/<id_cupo>: elimina un cupo (borrado lógico).

    Requiere el permiso cupo_destroy

    Args:
        id_cupo (int): Id del cupo a eliminar.

    Returns:
        Response: Respuesta vacía (204).

    Raises:
        NotFound: Si el cupo no existe o ya fue eliminado (404).
    
    validar_cupo_existente(id_cupo)
    servicio.delete_cupo(id_cupo)
    return "", 204
"""

# Para la concurrencia, si dos cambian o agregan el mismo cupo a la vez
@bp.errorhandler(IntegrityError)
def cupo_repetido(e):
    """
    Responde 409 si la base rechaza un cupo repetido.

    Pasa cuando dos usuarios crean o modifican el mismo cupo a la vez: los dos pasan
    validar_cupo_repetido y el segundo choca con el UniqueConstraint de sector y tipo de comida.
    commit() ya hizo el rollback.
    """
    return jsonify(error="Conflict", detalle="Ya existe un cupo para ese sector y tipo de comida"), 409

# metodos
def get_config():
    """
    Lee de la URL los filtros, el sentido del orden y la página del listado.

    Returns:
        tupla: (criterios, sentido, pagina, por_pagina): los filtros "sector" y
            "comida" (None si no vinieron), "asc" o "desc", la página pedida
            y la cantidad por página según la configuración del sistema.

    Raises:
        BadRequest: Si algún filtro no es un id numérico válido.
    """
    criterios = {
        "sector": leer_valor("sector"), 
        "comida": leer_valor("comida")
    }
    sentido = request.args.get("sentido", "asc")
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    por_pagina = Paginacion_Service().obtener_paginacion().elementos_por_pagina

    return criterios, sentido, pagina, por_pagina

def leer_valor(nombre):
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

def reqbody():
    """
    Lee el cuerpo JSON de la petición.

    Returns:
        dict | None: El JSON recibido, o None si el cuerpo no es un JSON válido.
    """
    return request.get_json(silent=True)

def separar(datos):
    """
    Separa los datos de un cupo recibidos en el body.

    Args:
        datos (dict): JSON ya validado con id_sector, id_tipo_comida y cantidad.

    Returns:
        tupla: (id_sector, id_tipo_comida, cantidad).
    """
    sec, comida, cant = datos["id_sector"], datos["id_tipo_comida"], datos["cantidad"]
    return sec, comida, cant