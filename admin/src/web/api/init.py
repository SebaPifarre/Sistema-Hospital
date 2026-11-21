import logging
from flask import Blueprint, jsonify, request
from src.web.api.sectores import bp as sectores
from src.web.api.cupos_api import bp as cupos
from src.web.api.personal import bp as personal
from src.web.api.api_entregas import bp as entregas
from src.web.api.auth import bp as auth
from src.web.api.pedido_api import api_pedido_bp as pedidos
from src.web.api.autorizacion_pedidos_api import api_autorizacion_bp as autorizacion
from src.web.api.resumenes import bp as resumenes
from src.web.api.consultas_comidas import bp as consultas_comidas
from src.web.api.solicitudes_comidas import bp as solicitudes_comidas
from src.web.api.api_fechas_autorizacion import bp as fechas_autorizacion
from src.web.api.almuerzos_residentes_api import bp as almuerzos_residentes
from src.web.api.configuraciones import bp as configuraciones
from werkzeug.exceptions import HTTPException, NotFound, Unauthorized, Forbidden # import not found/unauthorized/forbidden porque sino lo toma el error handler global (que tiene handler propio para esos codigos), y te muestra la pag de error

logger = logging.getLogger(__name__)

api_bp = Blueprint("api", __name__, url_prefix="/api")
api_bp.register_blueprint(sectores)
api_bp.register_blueprint(personal)
api_bp.register_blueprint(auth)
api_bp.register_blueprint(cupos)
api_bp.register_blueprint(pedidos)
api_bp.register_blueprint(autorizacion)
api_bp.register_blueprint(resumenes)
api_bp.register_blueprint(consultas_comidas)
api_bp.register_blueprint(solicitudes_comidas)
api_bp.register_blueprint(entregas)
api_bp.register_blueprint(fechas_autorizacion)
api_bp.register_blueprint(almuerzos_residentes)
api_bp.register_blueprint(configuraciones)

@api_bp.get("/health")
def health():
    """Responde 200 si la API está activa. Es público: el kiosco lo consulta para detectar la pérdida de conexión."""
    return jsonify(estado="ok"), 200


@api_bp.errorhandler(HTTPException)
@api_bp.errorhandler(NotFound)
@api_bp.errorhandler(Unauthorized)
@api_bp.errorhandler(Forbidden)
def error_HTTP(e):
    """Devuelve cualquier error HTTP como JSON: ``{"error", "detalle"}``.

    Si el error es un ``CampoInvalido`` agrega ``"campo"``, para que el portal muestre
    el mensaje junto al campo del formulario.
    """
    logger.warning("%s %s %s motivo=%s", e.code, request.method, request.path, e.description)
    cuerpo = {"error": e.name, "detalle": e.description}
    campo = getattr(e, "campo", None)
    if campo:
        cuerpo["campo"] = campo
    return jsonify(cuerpo), e.code
