from flask import Blueprint, request

bp = Blueprint("sectores", __name__, url_prefix="/sectores")

@bp.get("")
def get_sectores():
    # Todos los sectores
    return 0;


@bp.get("/<int:id_sector>")
def get_sector(id_sector):
    # Un sector en especifico
    return 0;

@bp.post("")
def post_sector():
    # Crear un sector
    data = request.get_json();
    return 0;

@bp.put("/<int:id_sector")
def put_sector(id_sector):
    # modificar sector
    return 0;

@bp.delete("/<int:id_sector")
def delete_sector(id_sector):
    # eliminar sector 
    return 0;