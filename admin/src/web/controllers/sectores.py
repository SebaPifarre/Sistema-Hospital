from src.core.servicios.servicio_sectores import ServicioSector as servicio
from src.core.validaciones.validador_servicio import validar_sector, validar_sector_existente, validar_nombre_repetido
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.exceptions import HTTPException, NotFound

# endpoints de la pagina, devuelven HTML

bp = Blueprint("sectores", __name__, url_prefix="/sectores")

@bp.get("/")
def pagina_principal():
    return render_template("sectores/index.html", sectores=servicio.get_all_sectores())


@bp.get("/nuevo/")
def formulario_alta():
    return render_template("sectores/form.html", datos=request.form,accion=url_for("sectores.dar_de_alta"))


@bp.post("/nuevo/")
def dar_de_alta():
    nom, desc = leer_form()
    try:
        validar_sector(nom, desc)
        validar_nombre_repetido(nom)
    except HTTPException as e:
        flash(e.description, "error")    # Conflict, bad request y notfound heredan de HTTPException, lo simplifico con un solo except
        return render_template("sectores/form.html", datos=request.form, accion=url_for("sectores.dar_de_alta")), e.code
    
    servicio.create_sector(nom, desc)
    flash("Sector creado", "success")
    return redirect(url_for("sectores.pagina_principal"))

@bp.get("<int:id_sector>/modificar/")
def boton_modificar(id_sector):
    sector_modificar = servicio.get_sector_by_id(id_sector)
    try:
        validar_sector_existente(id_sector)
    except NotFound as e:
        flash(e.description, "error")
        return redirect(url_for("sectores.pagina_principal"))
    
    return render_template("sectores/form.html", datos=sector_modificar, accion=url_for("sectores.modificar", id_sector=id_sector))


@bp.post("<int:id_sector>/modificar/")
def modificar(id_sector):
    nom, desc = leer_form()
    try:
        validar_sector_existente(id_sector)
        validar_sector(nom, desc)
        validar_nombre_repetido(nom, id_sector)
    except HTTPException as e:
        flash(e.description, "error")    # Conflict, bad request y notfound heredan de HTTPException, lo simplifico con un solo except
        return render_template("sectores/form.html", datos=request.form, accion=url_for("sectores.modificar", id_sector=id_sector)), e.code
    
    servicio.modify_sector(id_sector, nom, desc)
    flash("Sector modificado correctamente", "success")
    return redirect(url_for("sectores.pagina_principal"))


@bp.post("<int:id_sector>/eliminar/")
def eliminar(id_sector):
    try:
        validar_sector_existente(id_sector)
        # faltan las cosas de los chicos para ver si tiene cosas asociadas
    except HTTPException as e:
        flash(e.description, "error")
        return redirect(url_for("sectores.pagina_principal"))

    servicio.delete_sector(id_sector)
    flash("Sector eliminado correctamente", "success")
    return redirect(url_for("sectores.pagina_principal"))



# metodos
def leer_form():
    nom = request.form.get("nombre", "").strip()
    desc = request.form.get("descripcion", "").strip()
    return nom, desc