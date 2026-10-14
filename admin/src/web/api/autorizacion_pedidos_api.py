from flask import Blueprint, g, request, jsonify, session
from src.core.servicios import servicio_autorizacion
#from src.core.validaciones.validador_pedido import validar_datos_pedido
#from src.web.handlers.decorador_pedido import requiere_jefe_servicio
from werkzeug.exceptions import Conflict, HTTPException
from flask import current_app



api_autorizacion_bp = Blueprint("api_autorizacion", __name__, url_prefix="/api/authorizations")

servicio = servicio_autorizacion.ServicioAutorizacion


@api_autorizacion_bp.route("", methods=["GET"])
@requiere_servicio_alimentacion() # A implementar!!!
def listar_pedidos_pendientes_autorizados():
    pass

@api_autorizacion_bp.route("/<int:pedido_id>", methods=["GET"])
@requiere_servicio_alimentacion()
def obtener_detalle(pedido_id):
    pass

@api_autorizacion_bp.route("/<int:pedido_id>", methods=["PUT"])
@requiere_servicio_alimentacion()
def autorizar_pedido(pedido_id):
    pass

@api_autorizacion_bp.route("/<int:pedido_id>", methods=["POST"])
@requiere_servicio_alimentacion()
def rechazar_pedido(pedido_id):
    pass
