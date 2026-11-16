from src.core.modelos.configuracion.mantenimiento import Mantenimiento
from src.core.modelos.configuracion.paginacion import Paginacion
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.servicios.service_configuraciones import ConfiguracionesService
from src.core.servicios.mantenimiento_service import Mantenimiento_Service
from flask import Blueprint, render_template, request, redirect, url_for, flash
from datetime import time
from src.core.validaciones.validador_config import validar_cantidad_pag, validar_mensaje, validar_horarios_comidas, validar_hora_cierre
from sqlalchemy.exc import SQLAlchemyError
from src.web.controllers.auth import login_requerido
import logging

bp= Blueprint("configuracion", __name__, url_prefix="/configuracion")
servicio = ConfiguracionesService()
logger = logging.getLogger(__name__)


@bp.get('/')
@login_requerido
def pagina_principal():
    """Renderiza la vista principal de configuraciones del sistema.

    Consulta los servicios de mantenimiento y paginación para obtener el estado 
    actual de la plataforma (si el modo mantenimiento está activo, su mensaje 
    asociado y la cantidad de elementos a mostrar por página) y compila estos 
    datos para presentarlos en la plantilla de administración.

    Args:
        None (requiere sesión autenticada mediante el decorador @login_requerido).

    Returns:
         HTML renderizado de la plantilla 'configuraciones/index.html' 
        con el diccionario 'datos' cargado con los valores del sistema.
    """

    return render_template("configuraciones/index.html", datos=_datos_configuracion_formulario())
 
def _datos_configuracion_formulario():
    mantenimiento = servicio.obtener_config()
    paginacion = servicio.obtener_paginacion()
    horarios = servicio.obtener_horarios_comidas()

    datos = {
        "mantenimiento_activo": mantenimiento.mantenimiento_activo,
        "mensaje_mantenimiento": mantenimiento.mensaje_mantenimiento,
        "horario_corte_pedido": mantenimiento.horario_corte_pedido.strftime("%H:%M"),
        "elementos_por_pagina": paginacion.elementos_por_pagina,
        "horarios_comidas": horarios,
    }

    if request.method == "POST":
        datos["mantenimiento_activo"] = "mantenimiento_activo" in request.form
        datos["mensaje_mantenimiento"] = request.form.get(
            "mensaje_mantenimiento", datos["mensaje_mantenimiento"]
        )
        datos["horario_corte_pedido"] = request.form.get(
            "horario_corte_pedido", datos["horario_corte_pedido"]
        )
        datos["elementos_por_pagina"] = request.form.get(
            "elementos_por_pagina", datos["elementos_por_pagina"]
        )

        for horario in datos["horarios_comidas"]:
            id_comida = horario["id"]
            horario["horario_inicio"] = request.form.get(
                f"horarios_comidas[{id_comida}][horario_inicio]",
                horario["horario_inicio"],
            )
            horario["horario_fin"] = request.form.get(
                f"horarios_comidas[{id_comida}][horario_fin]",
                horario["horario_fin"],
            )

    return datos

@bp.post('/')
@login_requerido
def actualizar_config():
    """
        Actualiza la configuración general del sistema.
    
        Recibe un form con los nuevos parámetros para el modo mantenimiento 
        (estado de activación y mensaje) y el límite de elementos por página, 
        validando la información y aplicando los cambios en los servicios correspondientes.
    
        Returns:
            Response: redirige a la pagina principal donde se carga de nuevo la pagina configuraciones con los valores actualizados
    """
    datos = request.form.to_dict()
    paginacion = int(datos['elementos_por_pagina'])
    datos['mantenimiento_activo'] = 'mantenimiento_activo' in request.form
    validar_mensaje(datos['mensaje_mantenimiento'])
    validar_cantidad_pag(paginacion)
    horarios_existentes = servicio.obtener_horarios_comidas()
    horarios_comidas = {}
    for horario in horarios_existentes:
        id_comida = horario["id"]
        horarios_comidas[id_comida] = {
            "nombre": horario["nombre"],
            "id": id_comida,
            "horario_inicio": request.form.get(
                f"horarios_comidas[{id_comida}][horario_inicio]", ""
            ),
            "horario_fin": request.form.get(
                f"horarios_comidas[{id_comida}][horario_fin]", ""
            ),
        }
    validar_horarios_comidas(horarios_comidas, [h["id"] for h in horarios_existentes])
    validar_hora_cierre(datos['horario_corte_pedido'])
    horario_corte = time.fromisoformat(datos['horario_corte_pedido'])
    servicio.actualizar_config(
        datos['mensaje_mantenimiento'],
        datos['mantenimiento_activo'],
        horario_corte,
        horarios_comidas,
    )
    servicio.actualizar_paginacion(paginacion)
    flash("Configuraciones actualizadas", "success")
    return redirect(url_for("configuracion.pagina_principal"))

@bp.errorhandler(ValueError) 
def error_inesperado(error):
   """
       Manejador de excepciones para errores de validación de datos .
   
       Args:
            Excepción capturada con el detalle del error.
   
       Returns:
           Response: mensaje flash con el mensaje de error
   """ 
   flash(f"error : {str(error)}", "error")
   return render_template("configuraciones/index.html", datos=_datos_configuracion_formulario())

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    """
        Manejador de excepciones para errores relacionados con la base de datos 
    
        Args:
             Excepción de base de datos capturada.
    
        Returns:
            Response: mensaje flash con el mensaje de error
    """
    flash(f"error en la base de datos : {str(error)}", "error")
    return redirect(url_for("home"))

@bp.errorhandler(Exception) 
def error_interno(error): 
    """
        Manejador global de excepciones para cualquier error inesperado en el sistema.
    
        Args:
            Excepción general capturada.
    
        Returns:
            Response: mensaje flash con el mensaje de erro
   """
    flash(f"error interno : {str(error)}", "error")
    return redirect(url_for("home"))
