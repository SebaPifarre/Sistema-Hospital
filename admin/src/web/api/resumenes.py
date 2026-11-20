from flask import Blueprint, request, jsonify, g
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.servicios.resumen_service import ResumenService
from src.core.validaciones.validador_resumen import validar_parametros, validar_periodo_evolucion
from src.core.validaciones.validador_csv import validar_formato
from src.core.utils.exportacon_cdv import crear_respuesta_csv
from sqlalchemy.exc import SQLAlchemyError
from src.web.api.auth import requiere_permiso_api
bp= Blueprint("api_resumen", __name__, url_prefix="/summaries")

servicio=ResumenService()


@bp.get('/requests')
@requiere_permiso_api('resumen_pedido')
def resumen_pedidos():
    """Devuelve un resumen de solicitudes agrupado según los filtros recibidos.

    Los filtros se leen de la query string. Para usuarios jefes de servicio, el
    servicio fuerza el sector asignado. Requiere el permiso `resumen_pedido`.

    Args:
        Ninguno. Los parámetros se obtienen de `request.args`.

    Returns:
        flask.Response: Con `formato=json`, devuelve JSON con
        `filtro_aplicado_agrupacion` y `resumen` (HTTP 200). Con `formato=csv`,
        devuelve el archivo `resumen_pedidos.csv`.
    """
    fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por, condicion, formato, estado = _obtener_y_validar_parametros()
    usuario_actual = g.usuario 
    periodo_por = request.args.get('periodo_por') or None
    if periodo_por:
        validar_periodo_evolucion(periodo_por)
        if agrupar_por in ('dia', 'semana', 'mes'):
            raise ValueError("El período adicional solo se usa cuando la agrupación es sector, tipo_comida o tipo_solicitud.")
        if formato == 'csv':
            raise ValueError("La evolución por agrupación solo está disponible en formato JSON.")
        datos_resumen = servicio.obtener_evolucion_por_agrupacion(
            fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu,
            periodo_por, agrupar_por, usuario_actual.id, condicion, estado,
        )
    else:
        datos_resumen = servicio.obtener_resumen(
            fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu,
            agrupar_por, usuario_actual.id, condicion, estado,
        )
    
    if formato == "csv":
       columnas = ["agrupacion", "regulares", "excepciones", "residentes", "otros", "total"]
 
       return crear_respuesta_csv(
        datos_resumen,
        columnas,
        "resumen_pedidos.csv"
        )

    respuesta = {
        "filtro_aplicado_agrupacion": agrupar_por,
        "resumen": datos_resumen,
    }
    if periodo_por:
        respuesta["filtro_aplicado_periodo"] = periodo_por
    return jsonify(respuesta), 200
    

@bp.get('/authorizations')
@requiere_permiso_api('resumen_autorizacion')
def resumen_autorizadas():
    """Devuelve el resumen de solicitudes y autorizaciones por agrupación.

    Aplica los filtros de fecha, sector, tipo de comida, menú y categoría de
    solicitud. Requiere el permiso `resumen_autorizacion`.

    Args:
        Ninguno. Los parámetros se obtienen de `request.args`.

    Returns:
        flask.Response: Con `formato=json`, devuelve JSON con
        `filtro_aplicado_agrupacion` y `resumen` (HTTP 200). Con `formato=csv`,
        devuelve el archivo `resumen_autorizados.csv`.
    """
    fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por, condicion, formato, estado = _obtener_y_validar_parametros()
    datos_resumen= servicio.obtener_resumen_autorizaciones(fecha_desde,fecha_hasta,sector,tipo_comida,tipo_menu,agrupar_por,condicion,estado)

    if formato == "csv":
        columnas = [
            "agrupacion", "regulares", "excepciones", "residentes", "otros",
            "total_solicitudes", "total_autorizadas", "diferencia",
        ]
     
        return crear_respuesta_csv(
            datos_resumen,
            columnas,
            "resumen_autorizados.csv"
        )
    
    return jsonify({
            "filtro_aplicado_agrupacion": agrupar_por,
            "resumen": datos_resumen
        }), 200

@bp.get('/deliveries')
@requiere_permiso_api('resumen_entrega')
def resumen_entregas():
    """Devuelve un resumen de solicitudes autorizadas y entregas por agrupación.

    Aplica los filtros de fecha, sector, tipo de comida, menú y categoría de
    solicitud. Requiere el permiso `resumen_entrega`.

    Args:
        Ninguno. Los parámetros se obtienen de `request.args`.

    Returns:
        flask.Response: Con `formato=json`, devuelve JSON con
        `filtro_aplicado_agrupacion` y `resumen` (HTTP 200). Con `formato=csv`,
        devuelve el archivo `resumen_entregas.csv`.
    """
    fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por, condicion, formato, estado = _obtener_y_validar_parametros()
    datos_resumen= servicio.obtener_resumen_entregas(fecha_desde,fecha_hasta,sector,tipo_comida,tipo_menu,agrupar_por,condicion,estado)

    if formato == "csv":
        columnas = [
            "agrupacion", "regulares", "excepciones", "residentes", "otros",
            "total_autorizadas", "total_entregadas", "diferencia",
        ]
     
        return crear_respuesta_csv(
            datos_resumen,
            columnas,
            "resumen_entregas.csv"
        )
    
    return jsonify({
                "filtro_aplicado_agrupacion": agrupar_por,
                "resumen": datos_resumen
            }), 200

def _obtener_y_validar_parametros():
    """Lee los filtros de `request.args`, valida algunos y devuelve sus valores.

    Usa `dia` como agrupación por defecto y `todas` como categoría por defecto.
    El formato de salida se normaliza a `json` o `csv`; CSV exige ambas fechas.
    La validación de parámetros comprueba fechas, agrupación y existencia de
    tipo de comida, menú y sector.

    Returns:
        tuple: Valores en orden: `fecha_desde`, `fecha_hasta` (str | None),
        `sector`, `tipo_comida`, `tipo_menu` (int | None), `agrupar_por` (str),
        `condicion` (str) y `formato` (str).

    Raises:
        ValueError: Si el formato de salida, fechas, criterio de agrupación o
        filtros de catálogo no son válidos.
    """
    fecha_desde = request.args.get('fecha_desde')
    fecha_hasta = request.args.get('fecha_hasta')
    sector = request.args.get('sector', type=int)
    tipo_comida = request.args.get('tipo_comida', type=int)
    tipo_menu = request.args.get('tipo_menu', type=int)
    agrupar_por = request.args.get('agrupar_por', 'dia') # por defecto agrupa por dia
    condicion= request.args.get('condicion', 'todas')
    estado = request.args.get('estado')
    estado = estado.strip().lower() if estado else None
    formato= validar_formato(request.args.get('formato'), fecha_desde, fecha_hasta)
    
    validar_parametros(fecha_desde, fecha_hasta, tipo_comida, agrupar_por,tipo_menu ,condicion, sector, estado)
    
    return fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por, condicion, formato, estado



@bp.errorhandler(ValueError) 
def error_datos(error):
    """Convierte `ValueError` de este blueprint en una respuesta JSON 400.

    Args:
        error (ValueError): Excepción con el mensaje que se devolverá.

    Returns:
        tuple[flask.Response, int]: JSON con la clave `Error` y el código 400.
    """
    return jsonify({"Error": str(error)}), 400

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    """Convierte errores de SQLAlchemy de este blueprint en respuestas JSON 500.
    
        Args:
            error (SQLAlchemyError): Error de base de datos capturado.
    
        Returns:
            tuple[flask.Response, int]: JSON con la clave `error` y el código 500.
        """
    return jsonify(error=f"Error al conectarse con la base de datos: {str(error)}"), 500

@bp.errorhandler(Exception) 
def error_inesperado(error):
    """Convierte excepciones no manejadas de este blueprint en respuestas JSON 500.

    Args:
        error (Exception): Excepción capturada.

    Returns:
        tuple[flask.Response, int]: JSON con la clave `error` y el código 500.
    """ 
    return jsonify(error=f"Error en el sistema: {str(error)}"), 500

