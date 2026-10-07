from src.web.schemas.sectores import SectorGET, SectorPOST
from src.core.servicios.servicio_sectores import ServicioSector
from flask import Blueprint, request, jsonify

bp = Blueprint("sectores", __name__, url_prefix="/sectores")

@bp.get("")
def get_sectores():
    aux = ServicioSector.get_all_sectores()
    return jsonify({"data": [SectorGET.model_validate(sec).model_dump() for sec in aux]})


@bp.get("/<int:id_sector>")
def get_sector(id_sector):
    sector = ServicioSector.get_sector_by_id(id_sector)
    if sector is None:
        return jsonify({"error": "Sector no encontrado"}), 404
    return jsonify({"data": SectorGET.model_validate(sector).model_dump()})

@bp.post("")
def post_sector():
    req_body = request.get_json()
    datos = SectorPOST.model_validate(req_body)
    sector_nuevo = ServicioSector.create_sector(datos.nombre, datos.descripcion)
    return jsonify({"data": SectorGET.model_validate(sector_nuevo).model_dump()}), 201


@bp.put("/<int:id_sector>")
def put_sector(id_sector):
    # modificar sector
    return 0

@bp.delete("/<int:id_sector>")
def delete_sector(id_sector):
    # eliminar sector 
    return 0