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
    return jsonify({"error": str(error)}), 400

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    return jsonify(error=f"Error al conectarse con la base de datos: {str(error)}"), 500

@bp.errorhandler(Exception) 
def error_inesperado(error): 
    return jsonify(error=f"Error en el sistema: {str(error)}"), 500


