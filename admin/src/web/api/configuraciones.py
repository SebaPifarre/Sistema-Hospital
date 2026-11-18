from flask import Blueprint, request, jsonify
from src.core.servicios.service_configuraciones import ConfiguracionesService
from src.core.validaciones.validador_config import validar_cantidad_pag, validar_mensaje
from sqlalchemy.exc import SQLAlchemyError
from src.web.api.auth import requiere_permiso_api
# Es buena práctica ponerle el prefijo /api para no chocar con las rutas web
bp = Blueprint("api_configuracion", __name__, url_prefix="/api/configuracion")

servicio = ConfiguracionesService()


@bp.get('/')
def obtener_configuracion():
    """
    Obtiene la configuración general actual del sistema.

    Recupera el estado actual del modo mantenimiento, su mensaje asociado 
    y el límite de elementos por página configurados, devolviéndolos en formato JSON.

    Returns:
        Response: Respuesta JSON con los datos de configuración (200) 
        o un mensaje de error (400 o 500).
    """
    mantenimiento = servicio.obtener_config();
    paginacion = servicio.obtener_paginacion();
    horarios= servicio.obtener_horarios_comidas();
    datos = {
            "mantenimiento_activo": mantenimiento.mantenimiento_activo,
            "mensaje_mantenimiento": mantenimiento.mensaje_mantenimiento,
            "horario_corte_pedido": mantenimiento.horario_corte_pedido.strftime("%H:%M"),
            "elementos_por_pagina": paginacion.elementos_por_pagina,
            "horarios__comidas":horarios
    }
        
    return jsonify(datos), 200

@bp.errorhandler(ValueError) 
def error_datos(error):
    """
    Manejador de excepciones para errores de validación de datos .

    Args:
         Excepción capturada con el detalle del error.

    Returns:
        Response: Respuesta JSON con el detalle del error y código HTTP 400.
    """
    return jsonify({"error": str(error)}), 400

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    """
    Manejador de excepciones para errores relacionados con la base de datos 

    Args:
         Excepción de base de datos capturada.

    Returns:
        Response: Respuesta JSON con el mensaje descriptivo del error y código HTTP 500.
    """
    return jsonify(error=f"Error al conectarse con la base de datos: {str(error)}"), 500

@bp.errorhandler(Exception) 
def error_inesperado(error): 
    """
    Manejador global de excepciones para cualquier error inesperado en el sistema.

    Args:
        Excepción general capturada.

    Returns:
        Response: Respuesta JSON indicando el fallo del sistema y código HTTP 500.
    """
    return jsonify(error=f"Error en el sistema: {str(error)}"), 500


