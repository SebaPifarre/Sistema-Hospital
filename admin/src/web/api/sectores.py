from src.core.servicios.servicio_sectores import ServicioSector as servicio
from src.web.api.auth import requiere_permiso_api
from flask import Blueprint, request, jsonify
from src.core.validaciones.validador_sector import *
from src.core.validaciones.utils import *

# endpoints de la API, devuelven JSON

bp = Blueprint("sectores", __name__, url_prefix="/sectors")

@bp.get("/")
@requiere_permiso_api("sector_index")
def get_sectores():
    if (request.args.get("estado", "activo") == "todos"):
        aux = servicio.get_all_sectores()
    else:
        aux = servicio.get_all_sectores_activos()
    return jsonify(data=[s.to_dict() for s in aux]), 200


@bp.get("/<int:id_sector>")
@requiere_permiso_api("sector_show")
def get_sector(id_sector):
    validar_sector_existente(id_sector)
    return jsonify(data=servicio.get_sector_by_id(id_sector).to_dict_completo()), 200 # ok