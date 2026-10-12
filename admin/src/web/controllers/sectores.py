from src.core.servicios.servicio_sectores import ServicioSector as servicio
from src.core.servicios.servicio_tipo_comida import ServicioTipoComida as servicio_tipo_comida
from src.core.validaciones.validador_sector import validar_sector, validar_sector_existente, validar_nombre_repetido, validar_cupos
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.exceptions import HTTPException, NotFound
import math

# endpoints de la pagina, devuelven HTML

bp = Blueprint("sectores", __name__, url_prefix="/sectores")

POR_PAGINA = 25

@bp.get("/")
def pagina_principal():
    pagina, sectores, total, paginas = recibir_configuraciones()
    return render_template("sectores/index.html", sectores=sectores, total=total, pagina=pagina, paginas=paginas, tipos_de_comida=servicio_tipo_comida.get_all_tipos_de_comida())


@bp.get("/nuevo/")
def formulario_alta():
    return render_template("sectores/form.html", datos=request.form, tipos_de_comida=servicio_tipo_comida.get_all_tipos_de_comida(), accion=url_for("sectores.dar_de_alta"))


@bp.post("/nuevo/")
def dar_de_alta():
    nom, desc = leer_form()
    tipos_de_comida = servicio_tipo_comida.get_all_tipos_de_comida()
    cupos = leer_cupos(tipos_de_comida)
    try:
        validar_sector(nom, desc)
        validar_cupos(cupos)
        validar_nombre_repetido(nom)
    except HTTPException as e:
        flash(e.description, "error")    # Conflict, bad request y notfound heredan de HTTPException, lo simplifico con un solo except
        return render_template("sectores/form.html", datos=request.form, tipos_de_comida=tipos_de_comida, cupos=cupos, accion=url_for("sectores.dar_de_alta")), e.code
    
    servicio.create_sector(nom, desc, cupos)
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
    
    cupos = {c.id_tipo_comida: c.cantidad_de_comensales for c in sector_modificar.cupos}
    return render_template("sectores/form.html", datos=sector_modificar, tipos_de_comida=servicio_tipo_comida.get_all_tipos_de_comida(), cupos=cupos, accion=url_for("sectores.modificar", id_sector=id_sector))


@bp.post("<int:id_sector>/modificar/")
def modificar(id_sector):
    nom, desc = leer_form()
    tipos_de_comida = servicio_tipo_comida.get_all_tipos_de_comida()
    cupos = leer_cupos(tipos_de_comida)
    try:
        validar_sector_existente(id_sector)
        validar_sector(nom, desc)
        validar_cupos(cupos)
        validar_nombre_repetido(nom, id_sector)
    except HTTPException as e:
        flash(e.description, "error")    # Conflict, bad request y notfound heredan de HTTPException, lo simplifico con un solo except
        return render_template("sectores/form.html", datos=request.form, tipos_de_comida=tipos_de_comida, cupos=cupos, accion=url_for("sectores.modificar", id_sector=id_sector)), e.code
    
    servicio.modify_sector(id_sector, nom, desc, cupos)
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
    desc = request.form.get("descripcion", "").strip().replace("\r\n", "\n")   # el navegador manda cada salto de linea como dos caracteres
    return nom, desc

def leer_cupos(tipos_de_comida):
    cupos = {}
    for t in tipos_de_comida:
        nombre_campo = f"cupo_{t.id}"
        cantidad = request.form.get(nombre_campo, type=int)
        cupos[t.id] = cantidad
    return cupos

def recibir_configuraciones():
    nombre = request.args.get("nombre", "").strip()
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    sectores, total = servicio.buscar_sector(nombre=nombre, pagina=pagina, por_pagina=POR_PAGINA)
    paginas = max(math.ceil(total / POR_PAGINA), 1)
    return pagina, sectores, total, paginas