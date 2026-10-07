from flask import Blueprint
from src.web.api.sectores import bp as sectores

bp = Blueprint("api", __name__, url_prefix="/api")
bp.register_blueprint(sectores)