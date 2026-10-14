from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.servicios.servicio_cupos import ServicioCupo as servicio
from src.core.validaciones.validador_cupo import * 
from src.core.validaciones.utils import validar_JSON
from src.web.api.auth import requiere_permiso_api
from flask import Blueprint, request, jsonify, g
from werkzeug.exceptions import BadRequest

NUMERO_MAXIMO_POSTGRE = 2147483647

bp = Blueprint("cupos", __name__, url_prefix="/quotas")

@bp.get("/")
@requiere_permiso_api("cupo_index")
def get_cupos():
    criterios, sentido, pagina, por_pagina = get_config()
    validar_sector_del_jefe(g.usuario, criterios["sector"])
    if (es_jefe_de_servicio(g.usuario)):
        criterios["sector"] = g.usuario.sector_id
    pagina, cupos, total, paginas = servicio.buscar_cupos(criterios, sentido=sentido, pagina=pagina, por_pagina=por_pagina)
    return jsonify(data=[cupo.to_dict() for cupo in cupos], pagina=pagina, paginas=paginas, total=total), 200 

@bp.get("/<int:id_cupo>")
@requiere_permiso_api("cupo_show")
def get_cupo(id_cupo):
    validar_cupo_existente(id_cupo)
    cupo = servicio.get_cupo_by_id(id_cupo)
    validar_sector_del_jefe(g.usuario, cupo.id_sector)
    return jsonify(data=cupo.to_dict()), 200

@bp.post("/")
@requiere_permiso_api("cupo_new")
def crear_cupo():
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

@bp.delete("/<int:id_cupo>")
@requiere_permiso_api("cupo_destroy")
def borrar_cupo(id_cupo):
    validar_cupo_existente(id_cupo)
    servicio.delete_cupo(id_cupo)
    return "", 204


# metodos
def get_config():
    criterios = {
        "sector": leer_valor("sector"), 
        "comida": leer_valor("comida")
    }
    sentido = request.args.get("sentido", "asc")
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    por_pagina = Paginacion_Service().obtener_paginacion().elementos_por_pagina

    return criterios, sentido, pagina, por_pagina

def leer_valor(nombre):
    valor = request.args.get(nombre, "").strip()
    if (valor == ""):
        return None
    if (not (valor.isascii() and valor.isdigit()) or not (0 < int(valor) <= NUMERO_MAXIMO_POSTGRE)):
        raise BadRequest(f"El filtro {nombre} tiene que ser un id numerico valido")

    return int(valor)

def reqbody():
    return request.get_json(silent=True)

def separar(datos):
    sec, comida, cant = datos["id_sector"], datos["id_tipo_comida"], datos["cantidad"]
    return sec, comida, cant