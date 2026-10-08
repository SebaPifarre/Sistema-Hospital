from src.core.servicios.servicio_sectores import ServicioSector as servicio
from src.core.modelos.sector_related.sector import Sector
from flask import Blueprint, request, jsonify
from src.core.database import ValidacionException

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
    datos = request.get_json()

    if not isinstance(datos, dict):
        return jsonify(error="Se esperaba un objeto JSON"), 400

    nom = datos.get("nombre")
    desc = datos.get("descripcion")

    errores = {}
    if (not isinstance(nom, str)):
        errores["nombre"] = "El nombre es obligatorio y debe ser texto"

    if (not isinstance(desc, str)):
        errores["descripcion"] = "La descripcion es obligatoria y debe ser texto"

    if (errores):
        return jsonify(error="Datos invalidos", detalles=errores), 400

    try:
        Sector.validar(nom, desc)
    except ValidacionException as e:
        return jsonify(error="Datos invalidos", detalles=e.errores), 400

    sector_nuevo = servicio.create_sector(nom, desc)
    return jsonify(data=sector_nuevo.to_dict()), 201

    
@bp.put("/<int:id_sector>/")
def put_sector(id_sector):
    datos = request.get_json()

    if (not isinstance(datos, dict)):
        return jsonify(error="Se esperaba un objeto JSON"), 400

    sector_modificar = servicio.get_sector_by_id(id_sector)
    if (sector_modificar is None):
        return jsonify(error="Sector no encontrado"), 404

    nom = datos.get("nombre")
    desc = datos.get("descripcion")

    errores = {}
    if (not isinstance(nom, str)):
        errores["nombre"] = "El nombre es obligatorio y debe ser texto"

    if (not isinstance(desc, str)):
        errores["descripcion"] = "La descripcion es obligatoria y debe ser texto"

    if (errores):
        return jsonify(error="Datos invalidos", detalles=errores), 400

    try:
        Sector.validar(nom, desc)
    except ValidacionException as e:
        return jsonify(error="Datos invalidos", detalles=e.errores), 400

    sector_modificado = servicio.modify_sector(id_sector, nom, desc)
    return jsonify(data=sector_modificado.to_dict()), 200


@bp.delete("/<int:id_sector>/")
def delete_sector(id_sector):
    pude_eliminar = servicio.delete_sector(id_sector)
    if not pude_eliminar:
        return jsonify(error="Sector no encontrado"), 404 # no encontrado
    return "", 204 # salio bien y no hay cuerpo