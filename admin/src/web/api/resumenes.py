from flask import Blueprint, request, jsonify, g
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.servicios.resumen_service import ResumenService
from src.core.validaciones.validador_resumen import validar_parametros
from sqlalchemy.exc import SQLAlchemyError
from src.web.api.auth import requiere_permiso_api
bp= Blueprint("api_resumen", __name__, url_prefix="/summaries")

servicio=ResumenService()


@bp.get('/requests')
@requiere_permiso_api('resumen_pedido')
def resumen_pedidos():
    fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por = _obtener_y_validar_parametros()
    usuario_actual = g.usuario 
    datos_resumen = servicio.obtener_resumen(fecha_desde,fecha_hasta,sector,tipo_comida,tipo_menu,agrupar_por, usuario_actual.id)
    return jsonify({
        "filtro_aplicado_agrupacion": agrupar_por,
        "resumen": datos_resumen}), 200

@bp.get('/authorizations')
@requiere_permiso_api('resumen_autorizacion')
def resumen_autorizadas():
    fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por = _obtener_y_validar_parametros()
    datos_resumen= servicio.obtener_resumen_autorizaciones(fecha_desde,fecha_hasta,sector,tipo_comida,tipo_menu,agrupar_por)
    return jsonify({
            "filtro_aplicado_agrupacion": agrupar_por,
            "resumen": datos_resumen
        }), 200

@bp.get('/authorizations')
@requiere_permiso_api('resumen_entrega')
def resumen_entregas():
    fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por = _obtener_y_validar_parametros()
    datos_resumen= servicio.obtener_resumen_entregas(fecha_desde,fecha_hasta,sector,tipo_comida,tipo_menu,agrupar_por)
    return jsonify({
                "filtro_aplicado_agrupacion": agrupar_por,
                "resumen": datos_resumen
            }), 200

def _obtener_y_validar_parametros():
    fecha_desde = request.args.get('fecha_desde')
    fecha_hasta = request.args.get('fecha_hasta')
    sector = request.args.get('sector', type=int)
    tipo_comida = request.args.get('tipo_comida')
    tipo_menu = request.args.get('tipo_menu', type=int)
    agrupar_por = request.args.get('agrupar_por', 'dia') # por defecto agrupa por dia
    
    validar_parametros(fecha_desde, fecha_hasta, tipo_comida, agrupar_por)
    
    return fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por



@bp.errorhandler(ValueError) 
def error_datos(error):
    return jsonify({"Error": str(error)}), 400

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    return jsonify(error=f"Error al conectarse con la base de datos: {str(error)}"), 500

@bp.errorhandler(Exception) 
def error_inesperado(error): 
    return jsonify(error=f"Error en el sistema: {str(error)}"), 500

