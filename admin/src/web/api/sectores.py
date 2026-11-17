from src.core.servicios.servicio_sectores import ServicioSector as servicio
from src.web.api.auth import requiere_permiso_api
from flask import Blueprint, request, jsonify
from werkzeug.exceptions import BadRequest
from src.core.validaciones.validador_sector import *
from src.core.validaciones.utils import *

# endpoints de la API, devuelven JSON

bp = Blueprint("sectores", __name__, url_prefix="/sectors")

@bp.get("/")
@requiere_permiso_api("sector_index")
def get_sectores():
    """
    GET /api/sectors/: lista todos los sectores no eliminados

    requiere el permiso sector_index

    Query params:
        estado(str, opcional): "activo" (por defecto) devuelve solo los activos; "todos" incluye los inactivos

    Returns:
        Responde JSON con la lista de todos los sectores (200)

    Raises:
        BadRequest: Si estado no es "activo" ni "todos" (400).
    """
    estado = request.args.get("estado", "").strip() or "activo"    # vacio cuenta como el valor por defecto
    if (estado not in ("activo", "todos")):
        raise BadRequest("El estado tiene que ser activo o todos")
    if (estado == "todos"):
        aux = servicio.get_all_sectores()
    else:
        aux = servicio.get_all_sectores_activos()
    return jsonify(data=[s.to_dict() for s in aux]), 200


@bp.get("/<int:id_sector>")
@requiere_permiso_api("sector_show")
def get_sector(id_sector):
    """
    GET /api/sectors/<id_sector>: obtiene un sector con todos sus datos.

    Requiere el permiso sector_show. Incluye
    la fecha de creación y la de última modificación.

    Args:
        id_sector (int): Id del sector a buscar.

    Returns:
        Response: JSON con los datos completos del sector (200).

    Raises:
        NotFound: Si el sector no existe o fue eliminado (404).
    """
    validar_sector_existente(id_sector)
    return jsonify(data=servicio.get_sector_by_id(id_sector).to_dict_completo()), 200 # ok