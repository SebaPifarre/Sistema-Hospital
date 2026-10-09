from src.core.servicios.servicio_sectores import ServicioSector as servicio
from src.core.validaciones.validador_servicio import validar_sector
from flask import Blueprint, render_template, request, redirect, url_for, flash

# endpoints de la pagina, devuelven HTML

bp = Blueprint("sectores", __name__, url_prefix="/sectores")

@bp.get("/")
def pagina_principal():
    return render_template("sectores/index.html", sectores=servicio.get_all_sectores())

@bp.get("/nuevo")
def formulario_alta():
    return render_template("sectores/form.html", datos={})


@bp.post("/nuevo")
def dar_de_alta():
    nom = request.form.get("nombre")
    desc = request.form.get("descripcion")
    try:
        validar_sector(nom, desc)
    except ValueError as e:
        for err in e.args[0].values():
            flash(err, "error")
        return render_template("sectores/form.html", datos=request.form), 400

    servicio.create_sector(nom, desc)
    flash("Sector creado", "success")
    return redirect(url_for("sectores.pagina_principal"))