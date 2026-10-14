from flask import Blueprint, jsonify
from src.web.api.sectores import bp as sectores
from src.web.api.personal import bp as personal
from werkzeug.exceptions import HTTPException, NotFound # import not found porque sino lo toma el error handler global, y te muestra la pag de error
api_bp = Blueprint("api", __name__, url_prefix="/api")
api_bp.register_blueprint(sectores)
api_bp.register_blueprint(personal)

@api_bp.errorhandler(HTTPException)
@api_bp.errorhandler(NotFound)
def error_HTTP(e):
    return jsonify(error=e.name, detalle=e.description), e.code