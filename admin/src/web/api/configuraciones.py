from flask import Blueprint, request, jsonify
from src.core.servicios.service_configuraciones import ConfiguracionesService
from src.core.validaciones.validador_config import validar_cantidad_pag, validar_mensaje
from sqlalchemy.exc import SQLAlchemyError
from src.web.api.auth import requiere_permiso_api
# Es buena práctica ponerle el prefijo /api para no chocar con las rutas web
bp = Blueprint("api_configuracion", __name__, url_prefix="/configuracion")

servicio = ConfiguracionesService()


@bp.get('/')
def obtener_configuracion():
    """
    Devuelve la configuración general necesaria para el portal.

    Incluye mantenimiento, horario de corte, límite de paginación y horarios de
    comidas. Cada horario contiene `id`, `nombre`, `horario_inicio` y
    `horario_fin`.

    Returns:
        tuple[flask.Response, int]: Respuesta JSON con `mantenimiento_activo`,
        `mensaje_mantenimiento`, `horario_corte_pedido`, `elementos_por_pagina` y
        `horarios_comidas`, y estado HTTP 200.

    Raises:
        ValueError: Si falta una configuración requerida; el manejador del
            blueprint la convierte en una respuesta JSON 400.
        Exception: Si ocurre otro error durante la consulta; el manejador general
            del blueprint responde con JSON 500.
    """
    mantenimiento = servicio.obtener_config();
    paginacion = servicio.obtener_paginacion();
    horarios= servicio.obtener_horarios_comidas();
    datos = {
            "mantenimiento_activo": mantenimiento.mantenimiento_activo,
            "mensaje_mantenimiento": mantenimiento.mensaje_mantenimiento,
            "horario_corte_pedido": mantenimiento.horario_corte_pedido.strftime("%H:%M"),
            "elementos_por_pagina": paginacion.elementos_por_pagina,
            "horarios_comidas": horarios
    }
        
    return jsonify(datos), 200

@bp.errorhandler(ValueError) 
def error_datos(error):
    """
    Convierte los `ValueError` de este blueprint en respuestas JSON 400.

    Args:
        error (ValueError): Excepción con el mensaje que se devolverá.

    Returns:
        tuple[flask.Response, int]: JSON con la clave `error` y el código 400.
    """
    return jsonify({"error": str(error)}), 400

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    """
    Convierte errores de SQLAlchemy de este blueprint en respuestas JSON 500.

    Args:
        error (SQLAlchemyError): Error de base de datos capturado.

    Returns:
        tuple[flask.Response, int]: JSON con la clave `error` y el código 500.
    """
    return jsonify(error=f"Error al conectarse con la base de datos: {str(error)}"), 500

@bp.errorhandler(Exception) 
def error_inesperado(error): 
    """
    Convierte excepciones no manejadas de este blueprint en respuestas JSON 500.

    Args:
        error (Exception): Excepción capturada.

    Returns:
        tuple[flask.Response, int]: JSON con la clave `error` y el código 500.
    """
    return jsonify(error=f"Error en el sistema: {str(error)}"), 500


