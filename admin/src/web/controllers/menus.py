from src.core.servicios.servicio_menu import ServicioMenu as servicio
from flask import Blueprint, render_template

# endpoints de la pagina, devuelven HTML

bp = Blueprint("menus", __name__, url_prefix="/menus")

@bp.get("/")
def pagina_principal():
    return render_template("menus/index.html", menus=servicio.get_all_menus())
