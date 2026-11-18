from flask import Blueprint, request, jsonify, g
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.servicios.resumen_service import ResumenService
from src.core.validaciones.validador_resumen import validar_parametros
from src.core.validaciones.validador_csv import validar_formato
from src.core.utils.exportacon_cdv import crear_respuesta_csv
from sqlalchemy.exc import SQLAlchemyError
from src.web.api.auth import requiere_permiso_api
bp= Blueprint("api_resumen", __name__, url_prefix="/summaries")

servicio=ResumenService()


@bp.get('/requests')
@requiere_permiso_api('resumen_pedido')
def resumen_pedidos():
    """Obtiene el resumen de solicitudes.

    Procesa los parámetros de filtrado y agrupación recibidos por URL y 
    los delega al servicio de resúmenes para calcular métricas de pedidos
    según el usuario autenticado.

    Args:
        None (los parámetros provienen de request.args).

    Returns:
        tuple[Response, int]: Respuesta JSON con el filtro de agrupación 
        aplicado y los datos del resumen, junto con el código de estado 200 OK.
    """
    fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por, condicion, formato = _obtener_y_validar_parametros()
    usuario_actual = g.usuario 
    datos_resumen = servicio.obtener_resumen(fecha_desde,fecha_hasta,sector,tipo_comida,tipo_menu,agrupar_por, usuario_actual.id, condicion)
    
    if formato == "csv":
       columnas = ["agrupacion", "regulares", "excepciones", "residentes", "otros", "total"]
 
       return crear_respuesta_csv(
        datos_resumen,
        columnas,
        "resumen_pedidos.csv"
        )

    return jsonify({
        "filtro_aplicado_agrupacion": agrupar_por,
        "resumen": datos_resumen
    }), 200
    

@bp.get('/authorizations')
@requiere_permiso_api('resumen_autorizacion')
def resumen_autorizadas():
    """Obtiene el resumen de comidas autorizadas.

    Calcula los totales de viandas aprobadas/autorizadas aplicando los filtros
    de rango de fechas, sector, tipo de comida, menú y criterio de agrupación.

    Args:
        None (los parámetros provienen de request.args).

    Returns:
        tuple[Response, int]: Respuesta JSON con el criterio de agrupación 
        y la lista de resúmenes autorizados, junto con el código 200 OK.
    """
    fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por, condicion, formato = _obtener_y_validar_parametros()
    datos_resumen= servicio.obtener_resumen_autorizaciones(fecha_desde,fecha_hasta,sector,tipo_comida,tipo_menu,agrupar_por,condicion)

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
    """Obtiene el resumen entre comidas autorizadas y entregadas.

    Consulta las comidas entregadas contra las comidas 
    autorizadas, calculando totales y diferencias según la agrupación indicada.

    Args:
        None (los parámetros provienen de request.args).

    Returns:
        tuple[Response, int]: Respuesta JSON con la agrupación aplicada y
        los datos comparativos de entregas, junto con el código 200 OK.
    """
    fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por, condicion, formato = _obtener_y_validar_parametros()
    datos_resumen= servicio.obtener_resumen_entregas(fecha_desde,fecha_hasta,sector,tipo_comida,tipo_menu,agrupar_por,condicion)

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
    """Extrae y valida los parámetros de consulta de la petición.

    Obtiene los valores de rango de fecha, sector, tipo de comida, tipo de menú 
    y modalidad de agrupación enviados en la URL, y ejecuta las validaciones 
    de formato y coherencia sobre ellos.

    Returns:
        tuple: Tupla conteniendo en orden:
            - fecha_desde (str | None): Fecha inicial del rango (YYYY-MM-DD).
            - fecha_hasta (str | None): Fecha final del rango (YYYY-MM-DD).
            - sector (int | None): ID del sector a filtrar.
            - tipo_comida (str | None): Identificador o nombre del tipo de comida.
            - tipo_menu (int | None): ID del menú seleccionado.
            - agrupar_por (str): Criterio de agrupación ('dia', 'sector', 'tipo_comida', etc.).

    Raises:
        ValueError: Si los formatos de fecha o el criterio de agrupación no son válidos.
    """
    fecha_desde = request.args.get('fecha_desde')
    fecha_hasta = request.args.get('fecha_hasta')
    sector = request.args.get('sector', type=int)
    tipo_comida = request.args.get('tipo_comida', type=int)
    tipo_menu = request.args.get('tipo_menu', type=int)
    agrupar_por = request.args.get('agrupar_por', 'dia') # por defecto agrupa por dia
    condicion= request.args.get('condicion', 'todas')
    formato= validar_formato(request.args.get('formato'), fecha_desde, fecha_hasta)
    
    validar_parametros(fecha_desde, fecha_hasta, tipo_comida, agrupar_por,tipo_menu ,condicion, sector)
    
    return fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu, agrupar_por, condicion, formato



@bp.errorhandler(ValueError) 
def error_datos(error):
    """Manejador de excepciones para errores de validación de datos.

    Args:
       Instancia de la excepción capturada.

    Returns:
        tuple[Response, int]: Respuesta JSON con la descripción del error y código HTTP 400.
    """
    return jsonify({"Error": str(error)}), 400

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    """Manejador de excepciones para fallos en la base de datos.
    
        Args:
           Excepción de SQLAlchemy capturada.
    
        Returns:
            tuple[Response, int]: Respuesta JSON estructurada y código HTTP 500.
        """
    return jsonify(error=f"Error al conectarse con la base de datos: {str(error)}"), 500

@bp.errorhandler(Exception) 
def error_inesperado(error):
    """Manejador global de excepciones no contempladas.

    Args:
       Excepción general capturada.

    Returns:
        tuple[Response, int]: Respuesta JSON indicando error en el sistema y código HTTP 500.
    """ 
    return jsonify(error=f"Error en el sistema: {str(error)}"), 500

