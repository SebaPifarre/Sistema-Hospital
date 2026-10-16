from datetime import date
from flask import Blueprint, request, jsonify, session, current_app
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from werkzeug.exceptions import HTTPException, BadRequest, Conflict
from src.core.database import db
from src.core.servicios.servicio_entregas import servicio_entregas
from src.core.validaciones.validador_entregas import validador_entrega
from src.core.validaciones.utils import validar_JSON
from src.web.controllers.auth import requiere_permiso

# TODO: generar docstrings
# TODO: agregar permisos sobre entregas a los roles 

bp = Blueprint("api_deliveries", __name__, url_prefix="/api/deliveries")
POR_PAGINA = 25

CAMPOS_ENTREGA = ("id_tipo_comida", "id_menu", "id_responsable","usuario_que_entrega", "id_sector")

@bp.get("/")
@requiere_permiso("delivery_index")
def get_entregas():
    page = request.args.get('page', 1, type=int)
    filtros = {
        # si no se ingresa una fecha muestro el día de hoy ? muestro todas?
        "fecha": leer_fecha("fecha") or date.today(),
        "sector_id": request.args.get("sector_id", type=int),
        "tipo_comida_id": request.args.get("tipo_comida_id", type=int),
        # se puede recuperar desde la sesión tmb. Si quiero ver las del turno mando None
        "personal_id": request.args.get("usuario_id", type=int)
    }
    entregas, total = servicio_entregas.obtener_entregas_paginadas(filtros, page, POR_PAGINA)

    return jsonify({
        "total": total,
        "page": page,
        "por_pagina": POR_PAGINA,
        "entregas": entregas
    }), 200

# listo
@bp.post("/")
@requiere_permiso("delivery_create")
def post_entrega():
    datos = request.get_json()
    validar_JSON(datos)
    # separo la lista de personas de los datos de la entrega
    personas = datos["personas"]
    datos["usuario_que_entrega"] = usuario_actual_id()
    datos = {k: v for k, v in datos.items() if k in CAMPOS_ENTREGA}    # descarto lo que no corresponda
    validador_entrega.validar_campos(datos,personas)
    validador_entrega.validar_autorizaciones(datos,personas)
    validador_entrega.validar_no_entregadas(datos,personas)

    # el servicio completa fecha y hora, y registra todas las personas en una sola operacion
    entrega = servicio_entregas.registrar_entrega(datos, usuario_actual_id())
    servicio_entregas.agregar_personas(entrega.id,personas)
    return jsonify(mensaje="Entrega registrada exitosamente.", data=entrega.to_dict()), 201


@bp.get("/summary/")
@requiere_permiso("delivery_summary")
def get_resumen():
    fecha = leer_fecha("fecha")
    tipo_comida_id = request.args.get("tipo_comida_id", type=int)
    sector_id = request.args.get("sector_id", type=int)    # opcional
    if fecha is None and tipo_comida_id is None:
        fecha = date.today()    # sin parametros: el dia en curso
    resumen = servicio_entregas.obtener_resumen(fecha, tipo_comida_id, sector_id)
    return jsonify(data=resumen), 200


# listo
@bp.get("/<int:delivery_id>/")
@requiere_permiso("delivery_show")
def get_entrega(delivery_id):
    validador_entrega.validar_entrega(delivery_id)   
    return jsonify(data=servicio_entregas.obtener_entrega_id(delivery_id).to_dict()), 200



@bp.errorhandler(HTTPException)    # NotFound, BadRequest, UnprocessableEntity, Conflict, Forbidden, etc.
def error_http(error):
    return responder_error(error.description, error.code)

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    return responder_error(f"Error al conectarse con la base de datos. {str(error)}", 500)


@bp.errorhandler(Exception)
def error_inesperado(error):
    return responder_error(f"Error en el sistema. {str(error)}", 500)


def responder_error(mensaje, codigo):
    db.session.rollback()  
    return jsonify(error=mensaje), codigo


# metodos

def leer_fecha(nombre):
    # lee un parametro de fecha en formato AAAA-MM-DD; devuelve None si no viene
    valor = request.args.get(nombre)
    if not valor:
        return None
    try:
        return date.fromisoformat(valor)
    except ValueError:
        raise BadRequest(f"El parámetro '{nombre}' debe tener formato AAAA-MM-DD.")

def usuario_actual_id():
    return session.get("usuario_id")

def ve_todas_las_entregas():
    # Servicio de Alimentacion (reportes) ve todas; Sector Comedor solo las propias
    return session.get("rol") == "Servicio de Alimentación"