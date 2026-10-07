from pydantic import ValidationError
from src.core.servicios.servicio_sectores import ServicioSector
from src.web.schemas.sectores import SectorPOST
from flask import Blueprint, render_template, request, redirect, url_for, flash


# endpoints de la pagina, devuelven HTML

bp = Blueprint("sectores", __name__, url_prefix="/sectores")

@bp.get("/")
def pagina_principal():
    return render_template("sectores/index.html", sectores=ServicioSector.get_all_sectores())

@bp.get("/nuevo")
def formulario_alta():
    return render_template("sectores/form.html", datos={})

bp.post("/")
def dar_de_alta():
    try:
        datos = SectorPOST.model_validate(request.form)
    except ValidationError as e:
        errores = {}
        for err in e.errors():
            
        