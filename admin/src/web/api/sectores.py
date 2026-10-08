from src.core.servicios.servicio_sectores import ServicioSector as servicio
from flask import Blueprint, request, jsonify
from src.core.validaciones.validador_servicio import *
from src.core.validaciones.utils import *
# endpoints de la API, devuelven JSON

bp = Blueprint("sectores", __name__, url_prefix="/sectores")

@bp.get("/")
def get_sectores():
    aux = servicio.get_all_sectores()
    return jsonify(data=[s.to_dict() for s in aux])


@bp.get("/<int:id_sector>")
def get_sector(id_sector):
    sector = servicio.get_sector_by_id(id_sector)
    if sector is None:
        return jsonify(error="Sector no encontrado"), 404 # no encontrado
    return jsonify(data=sector.to_dict()), 200 # ok


@bp.post("/")
def post_sector():
    datos = request.get_json(silent=True)
    try:
        validar_JSON(datos)
        nom, desc = datos.get("nombre"), datos.get("descripcion")
        validar_sector(nom, desc)
    except ValueError as e:
        return jsonify(error="Datos invalidos", detalles=e.args[0]), 400
    return jsonify(data=servicio.create_sector(nom, desc).to_dict()), 201

    
@bp.put("/<int:id_sector>/")
def put_sector(id_sector):
    datos = request.get_json(silent=True)
    try:
        validar_JSON(datos)
        validar_sector_existente(id_sector)
        nom, desc = datos.get("nombre"), datos.get("descripcion")
        validar_sector(nom, desc)
    except LookupError as e:
        return jsonify(error=e.args[0]), 404
    except ValueError as e:
        return jsonify(error="Datos invalidos", detalles=e.args[0]), 400
    
    return jsonify(data=servicio.modify_sector(id_sector, nom, desc).to_dict()), 200


@bp.delete("/<int:id_sector>/")
def delete_sector(id_sector):
    pude_eliminar = servicio.delete_sector(id_sector)
    if not pude_eliminar:
        return jsonify(error="Sector no encontrado"), 404 # no encontrado
    return "", 204 # salio bien y no hay cuerpo