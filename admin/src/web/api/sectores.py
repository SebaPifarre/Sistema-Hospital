from src.core.servicios.servicio_sectores import ServicioSector
from flask import Blueprint, request, jsonify

bp = Blueprint("sectores", __name__, url_prefix="/sectores")

@bp.get("")
def get_sectores():
    aux = ServicioSector.get_all_sectores()
    return jsonify({"data": [sec.to_dict() for sec in aux]})


@bp.get("/<int:id_sector>")
def get_sector(id_sector):
    sector = ServicioSector.get_sector_by_id(id_sector)
    if sector is None:
        return jsonify({"error": "Sector no encontrado"}), 404
    return jsonify({"data": sector.to_dict()})

@bp.post("")
def post_sector():
    # Crear un sector
    data = request.get_json();
    return 0

@bp.put("/<int:id_sector>")
def put_sector(id_sector):
    # modificar sector
    return 0

@bp.delete("/<int:id_sector>")
def delete_sector(id_sector):
    # eliminar sector 
    return 0