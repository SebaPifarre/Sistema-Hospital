from src.core.modelos.configuracion.mantenimiento import Mantenimiento
from src.core.modelos.configuracion.paginacion import Paginacion
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.servicios.mantenimiento_service import Mantenimiento_Service
from src.web.handlers.roles import requiere_permiso
from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.core.validaciones.validador_config import validar_cantidad_pag, validar_mensaje
from sqlalchemy.exc import SQLAlchemyError
bp= Blueprint("configuracion", __name__, url_prefix="/configuracion")
servicio_m = Mantenimiento_Service()
servicio_p = Paginacion_Service()
@bp.get('/')
@requiere_permiso('configuracion')
def pagina_principal():
    datos={}
    mantenimiento= servicio_m.obtener_config()
    datos['mensaje_mantenimiento']= mantenimiento.mensaje_mantenimiento
    datos['mantenimiento_activo'] = mantenimiento.mantenimiento_activo
    paginacion= servicio_p.obtener_paginacion()
    datos['elementos_por_pagina']= paginacion.elementos_por_pagina
    return render_template("configuraciones/index.html", datos=datos)
 


@bp.post('/')
@requiere_permiso('configuracion')
def actualizar_config():
    datos = request.form.to_dict()
    paginacion = int(datos['elementos_por_pagina'])
    datos['mantenimiento_activo'] = 'mantenimiento_activo' in request.form
    validar_mensaje(datos['mensaje_mantenimiento'])
    validar_cantidad_pag(paginacion)
    servicio_m.actualizar_config(datos['mensaje_mantenimiento'], datos['mantenimiento_activo'])
    servicio_p.actualizar_paginacion(paginacion)
    flash("Configuraciones actualizadas", "success")
    return redirect(url_for("configuracion.pagina"))

@bp.errorhandler(ValueError) 
def error_inesperado(error): 
   flash(f"error : {str(error)}","error" )
   return pagina_principal()

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    flash(f"error en la base de datos : {str(error)}", "error")
    return redirect(url_for("home"))

@bp.errorhandler(Exception) 
def error_interno(error): 
    flash(f"error interno : {str(error)}", "error")
    return redirect(url_for("home"))

