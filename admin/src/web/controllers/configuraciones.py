from src.core.modelos.configuracion.mantenimiento import Mantenimiento
from src.core.modelos.configuracion.paginacion import Paginacion
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.servicios.mantenimiento_service import Mantenimiento_Service
from flask import Blueprint, render_template, request, redirect, session, url_for, flash
from src.core.validaciones.validador_config import validar_cantidad_pag, validar_mensaje
import logging

bp= Blueprint("configuracion", __name__, url_prefix="/configuracion")
servicio_m = Mantenimiento_Service()
servicio_p = Paginacion_Service()
logger = logging.getLogger(__name__)

@bp.get('/')
#@requiere_permiso('configuracion')
def pagina_principal():
    try:
        datos={}
        mantenimiento= servicio_m.obtener_config()
        datos['mensaje_mantenimiento']= mantenimiento.mensaje_mantenimiento
        datos['mantenimiento_activo'] = mantenimiento.mantenimiento_activo
        paginacion= servicio_p.obtener_paginacion()
        datos['elementos_por_pagina']= paginacion.elementos_por_pagina
        return render_template("configuraciones/index.html", datos=datos)
    except Exception as e:
        logger.error("Error al obtener configuraciones: %s", str(e))
        flash(str(e)+" , error")
        return redirect(url_for("home"))


@bp.post('/')
#@requiere_permiso('configuracion')
def actualizar_config():
    try:
        datos = request.form.to_dict()
        paginacion = int(datos['elementos_por_pagina'])
        datos['mantenimiento_activo'] = 'mantenimiento_activo' in request.form
        validar_mensaje(datos['mensaje_mantenimiento'])
        validar_cantidad_pag(paginacion)
        servicio_m.actualizar_config(datos['mensaje_mantenimiento'], datos['mantenimiento_activo'])
        servicio_p.actualizar_paginacion(paginacion)
        flash("Configuraciones actualizadas")
        logger.info("Configuraciones actualizadas por el usuario %s", session.get('user_id'))
        return redirect(url_for("configuracion.pagina"))
    except ValueError as e:
         flash(str(e)+ " , error")
         logger.error("Error de validación al actualizar configuraciones: %s", str(e))
         return pagina_principal()
    except Exception as e:
         flash(str(e)+" , error")
         logger.error("Error al actualizar configuraciones: %s", str(e))
         return redirect(url_for("home"))

