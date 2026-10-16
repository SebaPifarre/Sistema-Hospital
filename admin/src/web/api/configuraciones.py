from flask import Blueprint, request, jsonify
from src.core.servicios.mantenimiento_service import Mantenimiento_Service
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.validaciones.validador_config import validar_cantidad_pag, validar_mensaje
from sqlalchemy.exc import SQLAlchemyError
from src.web.api.auth import requiere_permiso_api
# Es buena práctica ponerle el prefijo /api para no chocar con las rutas web
bp = Blueprint("api_configuracion", __name__, url_prefix="/api/configuracion")

servicio_m = Mantenimiento_Service()
servicio_p = Paginacion_Service()


@bp.get('/')
@requiere_permiso_api('configuracion') # Usa tu decorador de permisos para APIs
def obtener_configuracion():
    """
    Obtiene la configuración general actual del sistema.

    Recupera el estado actual del modo mantenimiento, su mensaje asociado 
    y el límite de elementos por página configurados, devolviéndolos en formato JSON.

    Returns:
        Response: Respuesta JSON con los datos de configuración (200) 
        o un mensaje de error (400 o 500).
    """
    mantenimiento = servicio_m.obtener_config()
    paginacion = servicio_p.obtener_paginacion()
    datos = {
            "mantenimiento_activo": mantenimiento.mantenimiento_activo,
            "mensaje_mantenimiento": mantenimiento.mensaje_mantenimiento,
            "elementos_por_pagina": paginacion.elementos_por_pagina
    }
        
    return jsonify(datos), 200


@bp.put('/')
@requiere_permiso_api('configuracion')
def actualizar_configuracion():
    """
    Actualiza la configuración general del sistema.

    Recibe un cuerpo JSON con los nuevos parámetros para el modo mantenimiento 
    (estado de activación y mensaje) y el límite de elementos por página, 
    validando la información y aplicando los cambios en los servicios correspondientes.

    Returns:
        Response: Respuesta JSON de éxito con mensaje confirmatorio (200) 
        o un mensaje de error (400 o 500).
    """

    datos = request.get_json()
        
    if not datos:
     raise ValueError({"error": "No se envió un cuerpo JSON válido"})
    m_activo = datos.get('mantenimiento_activo', False)
    mensaje = datos.get('mensaje_mantenimiento', '')
    elementos_pag = datos.get('elementos_por_pagina')
        
    if elementos_pag is None:
        raise ValueError({"error": "El campo 'elementos_por_pagina' es obligatorio"})
    elementos = int(elementos_pag)
    validar_mensaje(mensaje)
    validar_cantidad_pag(elementos)
    servicio_m.actualizar_config(mensaje, bool(m_activo))
    servicio_p.actualizar_paginacion(elementos)

    return jsonify({"mensaje": "Configuraciones actualizadas con éxito"}), 200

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


