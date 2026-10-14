from flask import Blueprint, request, jsonify
from src.core.servicios.mantenimiento_service import Mantenimiento_Service
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.validaciones.validador_config import validar_cantidad_pag, validar_mensaje

# Es buena práctica ponerle el prefijo /api para no chocar con las rutas web
bp = Blueprint("api_configuracion", __name__, url_prefix="/api/configuracion")

servicio_m = Mantenimiento_Service()
servicio_p = Paginacion_Service()


@bp.get('/')
# @requiere_permiso_api('configuracion') # Usa tu decorador de permisos para APIs
def obtener_configuracion():
    try:
        mantenimiento = servicio_m.obtener_config()
        paginacion = servicio_p.obtener_paginacion()
        datos = {
            "mantenimiento_activo": mantenimiento.mantenimiento_activo,
            "mensaje_mantenimiento": mantenimiento.mensaje_mantenimiento,
            "elementos_por_pagina": paginacion.elementos_por_pagina
        }
        
        return jsonify(datos), 200
        
    except Exception as e:
        return jsonify({"error": "Error al obtener configuraciones", "detalle": str(e)}), 500


@bp.put('/')
# @requiere_permiso_api('configuracion')
def actualizar_configuracion():
    try:
        datos = request.get_json()
        
        if not datos:
            return jsonify({"error": "No se envió un cuerpo JSON válido"}), 400
        m_activo = datos.get('mantenimiento_activo', False)
        mensaje = datos.get('mensaje_mantenimiento', '')
        elementos_pag = datos.get('elementos_por_pagina')
        
        if elementos_pag is None:
            return jsonify({"error": "El campo 'elementos_por_pagina' es obligatorio"}), 400
        elementos = int(elementos_pag)
        validar_mensaje(mensaje)
        validar_cantidad_pag(elementos)
        servicio_m.actualizar_config(mensaje, bool(m_activo))
        servicio_p.actualizar_paginacion(elementos)

        return jsonify({"mensaje": "Configuraciones actualizadas con éxito"}), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
        
    except Exception as e:
        return jsonify({"error": "Error interno del servidor", "detalle": str(e)}), 500