from src.core.servicios.servicio_sectores import ServicioSector as servicio
from src.web.controllers.auth import requiere_permiso
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.validaciones.validador_sector import validar_sector, validar_sector_existente, validar_nombre_repetido, validar_personal_asociado, validar_pedidos_asociados, validar_usuarios_asociados, validar_jefes, validar_no_es_residentes
from flask import Blueprint, render_template, request, redirect, session, url_for, flash
from werkzeug.exceptions import HTTPException, NotFound
import logging

# endpoints de la pagina, devuelven HTML

bp = Blueprint("sectores", __name__, url_prefix="/sectores")
logger = logging.getLogger(__name__)

@bp.get("/")
@requiere_permiso("sector_index")
def pagina_principal():
    """
    Pagina principal que lista los sectores con filtros, orden y paginacion

    Requiere el permiso sector_index. Pasa los jefes con sector para el filtro
    y los jefes de cada sector de la pagina para la columna de la tabla
    """
    pagina, sectores, total, paginas = recibir_configuraciones()
    return render_template("sectores/index.html", sectores=sectores, total=total, pagina=pagina, paginas=paginas, jefes_con_sector=servicio.get_jefes_con_sector(),
                           jefes_por_sector=servicio.get_jefes_por_sector([s.id for s in sectores]))


@bp.get("/nuevo/")
@requiere_permiso("sector_new")
def formulario_alta():
    """
    Muestra el formulario para dar de alta un nuevo sector

    Requiere el permiso sector_new. Pasa solo los jefes de servicio que todavia
    no tienen sector, porque son los unicos que se pueden asociar
    """
    jefes = servicio.get_jefes_disponibles()
    return render_template("sectores/form.html", datos=request.form, jefes_disponibles=jefes, accion=url_for("sectores.dar_de_alta"))


@bp.post("/nuevo/")
@requiere_permiso("sector_new")
def dar_de_alta():
    """
    Procesa el formulario para dar de alta un nuevo sector

    Requiere el permiso sector_new. Si alguna validacion falla vuelve a mostrar
    el formulario con lo que se cargo y el error, sino redirige al listado
    """
    nom, desc = leer_form()
    jefes = leer_jefes()
    try:
        validar_sector(nom, desc)
        validar_nombre_repetido(nom)
        validar_jefes(jefes)
    except HTTPException as e:
        flash(e.description, "error")    # Conflict, bad request y notfound heredan de HTTPException, lo simplifico con un solo except
        return render_template("sectores/form.html", datos=request.form, jefes_disponibles=servicio.get_jefes_disponibles(), jefes_elegidos=jefes, accion=url_for("sectores.dar_de_alta")), e.code
    
    servicio.create_sector(nom, desc, jefes)
    flash("Sector creado", "success")
    return redirect(url_for("sectores.pagina_principal"))

@bp.get("<int:id_sector>/modificar/")
@requiere_permiso("sector_update")
def boton_modificar(id_sector):
    """
    Muestra el formulario para modificar un sector existente

    Requiere el permiso sector_update. Pasa los jefes que ya tiene el sector
    y los que se le pueden agregar. Al sector Residentes no se le pasan jefes:
    el formulario muestra en su lugar por qué no lleva

    Args:
        id_sector: ID del sector que se desea modificar
    """
    validar_sector_existente(id_sector)
    sector_modificar = servicio.get_sector_by_id(id_sector)
    if (sector_modificar.es_residentes):
        return render_template("sectores/form.html", datos=sector_modificar, es_residentes=True, accion=url_for("sectores.modificar", id_sector=id_sector))
    return render_template("sectores/form.html", datos=sector_modificar, jefes_actuales=servicio.get_jefes_del_sector(id_sector), jefes_disponibles=servicio.get_jefes_disponibles(), accion=url_for("sectores.modificar", id_sector=id_sector))


@bp.post("<int:id_sector>/modificar/")
@requiere_permiso("sector_update")
def modificar(id_sector):
    """
    Procesa el formulario para modificar un sector que ya existe

    Requiere el permiso sector_update. Los jefes que se destildan quedan sin sector.
    Si alguna validacion falla vuelve a mostrar el formulario con el error,
    si no redirige al listado

    Args:
        id_sector: ID del sector que se desea modificar
    """
    nom, desc = leer_form()
    jefes = leer_jefes()
    try:   # Lo hago aca porque no va a la pagina principal
        validar_sector_existente(id_sector)
        validar_sector(nom, desc)
        validar_nombre_repetido(nom, id_sector)
        validar_jefes(jefes, id_sector)
    except HTTPException as e:
        flash(e.description, "error")    # Conflict, bad request y notfound heredan de HTTPException, lo simplifico con un solo except
        accion = url_for("sectores.modificar", id_sector=id_sector)
        sector = servicio.get_sector_by_id(id_sector)
        if (sector is not None and sector.es_residentes):
            return render_template("sectores/form.html", datos=request.form, es_residentes=True, accion=accion), e.code
        return render_template("sectores/form.html", datos=request.form, jefes_actuales=servicio.get_jefes_del_sector(id_sector), jefes_disponibles=servicio.get_jefes_disponibles(), jefes_elegidos=jefes, accion=accion), e.code
    
    servicio.modify_sector(id_sector, nom, desc, jefes)
    logger.info("Sector modificado correctamente con id %s por el usuario %s", id_sector, session.get('user_id'))
    flash("Sector modificado correctamente", "success")
    return redirect(url_for("sectores.pagina_principal"))


@bp.post("<int:id_sector>/eliminar/")
@requiere_permiso("sector_destroy")
def eliminar(id_sector):
    """
    Procesa el formulario para eliminar un sector existente

    Requiere el permiso sector_destroy. No se puede eliminar si es el sector Residentes
    o si tiene personal, usuarios o pedidos asociados, en ese caso el manejador de errores avisa en el listado

    Args:
        id_sector: ID del sector que se desea eliminar
    """
    validar_sector_existente(id_sector)
    validar_no_es_residentes(id_sector)
    validar_personal_asociado(id_sector)
    validar_usuarios_asociados(id_sector)
    validar_pedidos_asociados(id_sector)
    servicio.delete_sector(id_sector)
    flash("Sector eliminado correctamente", "success")
    logger.info("Sector eliminado correctamente con id %s por el usuario %s", id_sector, session.get('user_id'))
    return redirect(url_for("sectores.pagina_principal"))

@bp.post("<int:id_sector>/activar")
@requiere_permiso("sector_update")
def activar(id_sector):
    """
    Activa un sector existente

    Requiere el permiso sector_update

    Args:
        id_sector: ID del sector que se va a activarr
    """
    validar_sector_existente(id_sector)
    servicio.activate_sector(id_sector)
    flash("Sector activado correctamente", "success")
    logger.info("Sector activado correctamente con id %s por el usuario %s", id_sector, session.get('user_id'))
    return redirect(url_for("sectores.pagina_principal"))

@bp.post("<int:id_sector>/desactivar")
@requiere_permiso("sector_update")
def desactivar(id_sector):
    """
    Desactiva un sector existente

    Requiere el permiso sector_update. No se puede desactivar si tiene usuarios asociados

    Args:
        id_sector: ID del sector que se desea desactivar
    """
    validar_sector_existente(id_sector)
    validar_usuarios_asociados(id_sector)
    servicio.deactivate_sector(id_sector)
    flash("Sector desactivado correctamente", "success")
    logger.info("Sector desactivado correctamente con id %s por el usuario %s", id_sector, session.get('user_id'))
    return redirect(url_for("sectores.pagina_principal"))


# manejadores de errores

@bp.errorhandler(HTTPException)
@bp.errorhandler(NotFound)
def error_HTTP(e):
    """
    Manejador de excepciones HTTP de las rutas de sectores

    Muestra el mensaje del error en el listado en vez de una pagina de error

    Args:
        e: excepcion capturada con el detalle del error
    """
    flash(e.description, "error")
    logger.warning("Error HTTP %s: %s", e.code, e.description)
    return redirect(url_for("sectores.pagina_principal"))


# metodos
def leer_form():
    """
    Lee el nombre y la descripcion del formulario, le saco los espacioso al principio y al final

    Returns:
        Una tupla (nombre, descripcion)
    """
    nom = request.form.get("nombre", "").strip()
    desc = request.form.get("descripcion", "").strip().replace("\r\n", "\n")   # el navegador manda cada salto de linea como dos caracteres
    return nom, desc

def leer_jefes():
    """
    Lee los IDs de los jefes tildados en el formulario

    Returns:
        lista de IDs de jefes de servicio
    """
    return request.form.getlist("jefes", type=int)

def recibir_configuraciones():
    """
    Lee los criterios de busqueda desde los parametros de la URL y busca los sectores

    Returns:
        Una tupla (pagina, sectores, total, paginas), los parametros del filtro, orden y paginacion
    """
    criterios = {
        "nombre": request.args.get("nombre", "").strip() or None,
        "activo": {"activo": True, "inactivo": False}.get(request.args.get("estado")),
        "jefe": request.args.get("jefe", type=int) 
    }
    sentido = request.args.get("sentido", "asc")
    orden = request.args.get("orden", "nombre")
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    por_pagina = Paginacion_Service().obtener_paginacion().elementos_por_pagina
    return servicio.buscar_sector(criterios, orden=orden, sentido=sentido, pagina=pagina, por_pagina=por_pagina)