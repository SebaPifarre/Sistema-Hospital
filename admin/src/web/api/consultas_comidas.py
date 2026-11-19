import math
from flask import Blueprint, request, jsonify
from datetime import datetime, date
from src.core.servicios.service_configuraciones import ConfiguracionesService
from src.core.utils.hora_local import hoy_local
from src.core.servicios.consultas_comidas_service import ComidasService
from src.core.servicios.servicio_sectores import ServicioSector
from src.core.servicios.servicio_tipo_comida import ServicioTipoComida
from src.core.modelos.schema.consulta_comida import PaginatedComidasSchema
from src.core.validaciones.validador_comidas import validar_id
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.validaciones.validador_consultas_comidas import validar_parametros
from src.core.utils.exportacon_cdv import crear_respuesta_csv, preparar_filas_csv
from src.core.validaciones.validador_csv import validar_formato
from sqlalchemy.exc import SQLAlchemyError
from src.web.api.auth import requiere_permiso_api
bp=Blueprint("api_consultas_comidas", __name__, url_prefix="/authorized-meals")


paginacion=ConfiguracionesService()
servicio= ComidasService()



def formatear_comida(solicitud, personal):
    """
    Arma la salida de una solicitud de comida para los listados de la API.

    La usan GET /authorized-meals y GET /meal-requests, para que las dos respondan igual.

    Args:
        solicitud (Solicitud): La solicitud de comida.
        personal (Personal): La persona a la que pertenece.

    Returns:
        dict: fecha de retiro, tipo de comida, estado de la solicitud, si ya fue entregada,
        sector, menú y datos de la persona (con su person_id).
    """
    return {
        "fecha_retiro": solicitud.fecha_para_retiro,
        "tipo_comida": solicitud.id_tipo_comida,
        "estado": solicitud.estado.nombre.lower(),
        "ya_entregada": solicitud.id_entrega is not None,
        "sector_id": solicitud.id_sector,
        "menu": {"id": solicitud.menu.id, "nombre": solicitud.menu.name},
        "persona": {
            "id": personal.id,    # person_id, necesario para registrar la entrega (POST /deliveries)
            "dni": personal.dni,
            "nombre": personal.nombre,
            "apellido": personal.apellido,
            "sector_id": personal.sector_id,
        },
    }


@bp.get('/')
@requiere_permiso_api('comida_show')
def consultar_comidas():
    """
    Obtiene un listado paginado y filtrado de las comidas autorizadas en el sistema.

    Recupera los parámetros de búsqueda opcionales desde la URL (fecha, DNI, nombre/apellido, 
    sector y tipo de comida), valida que se proporcione al menos uno, y procesa la paginación 
    de los resultados obtenidos.

    Returns:
        Response: Respuesta JSON con la estructura paginada de comidas (200) 
        o un mensaje de error (400 o 500).
    """
    POR_PAGINA = paginacion.obtener_paginacion().elementos_por_pagina
    fecha_desde = request.args.get('fecha_desde')
    fecha_hasta= request.args.get('fecha_hasta')
    dni = request.args.get('dni', type=int)
    nya = request.args.get('nya')
    sector = request.args.get('sector', type=int)
    tipo_comida = request.args.get('tipo_comida', type=int)
    formato= validar_formato(request.args.get('formato', 'json'), fecha_desde, fecha_hasta)
    pagina = max(request.args.get("pagina", 1, type=int), 1)

    validar_parametros(fecha_desde, fecha_hasta, sector, tipo_comida)
    resultados, total = servicio.buscar_autorizadas(fecha_desde, fecha_hasta, dni, nya, sector, tipo_comida, pagina, POR_PAGINA, formato)

    if formato == "csv":

        filas = preparar_filas_csv(resultados)

        columnas = [
            "fecha",
            "apellido y nombre",
            "DNI",
            "sector",
            "desayuno",
            "almuerzo",
            "merienda",
            "cena",
            "tipo de menú"
        ]

        return crear_respuesta_csv(
            filas,
            columnas,
            "comidas_autorizadas.csv"
        )
    paginas = max(math.ceil(total / POR_PAGINA), 1)
    # Formatear la salida
    items_formateados = []
    for Solicitud, Personal in resultados:
        items_formateados.append(formatear_comida(Solicitud, Personal))

        # Prepara el diccionario global de PaginatedComidasSchema
    datos_a_serializar = {
         "total_registros": total,
         "pagina_actual": pagina,
         "por_pagina": POR_PAGINA,
         "total_paginas": paginas,
         "comidas": items_formateados
        }

        # Instancia el esquema y serializa con .dump()
    schema = PaginatedComidasSchema()
    resultado_json = schema.dump(datos_a_serializar)

    return jsonify(resultado_json), 200


@bp.get('/sectores')
@requiere_permiso_api('comida_index')
def listar_sectores():
    """
    Obtiene el listado completo de sectores disponibles en el hospital.

    Consulta todos los sectores registrados en el sistema y devuelve una lista 
    con sus identificadores y nombres para su uso en interfaces de filtrado.

    Returns:
        Response: Respuesta JSON con la lista de sectores (200).
    """
    sectores = ServicioSector.get_all_sectores()
    resultado = [{ "nombre": s.nombre, "id": s.id} for s in sectores]
    return jsonify(resultado), 200
 

@bp.get('/sectores-pendientes')
@requiere_permiso_api('comida_index')
def listar_sectores_pendientes():
    """
    Obtiene los sectores con comidas autorizadas pendientes de entrega.

    Parámetros de consulta: tipo_comida (obligatorio) y fecha (AAAA-MM-DD, por defecto hoy).
    Lo usa el kiosco del Sector Comedor para buscar por sector.

    Returns:
        Response: Respuesta JSON con una lista de {id, nombre, pendientes}, de mayor a menor
        cantidad de pendientes (200), o un mensaje de error (400).
    """
    tipo_comida = request.args.get('tipo_comida', type=int)
    if tipo_comida is None:
        raise ValueError("Debe indicar el tipo de comida.")
    fecha = request.args.get('fecha')
    if fecha:
        try:
            fecha = datetime.strptime(fecha, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("La fecha debe tener formato AAAA-MM-DD.")
    else:
        fecha = hoy_local()
    return jsonify(servicio.pendientes_por_sector(fecha, tipo_comida)), 200


@bp.get('/tipos-comida')
@requiere_permiso_api('comida_index')
def listar_tipos_comida():
    """
    Obtiene el listado completo de tipos de comida disponibles en el sistema.

    Consulta todas las opciones de tipos de comida y devuelve una lista 
    con sus identificadores y descripciones para facilitar la selección en filtros.

    Returns:
        Response: Respuesta JSON con la lista de tipos de comida (200).
    """
    tipos = ServicioTipoComida.get_all_tipos_de_comida()
    resultado = [{ "nombre": t.tipo, "id": t.id } for t in tipos]
    return jsonify(resultado), 200
  
@bp.get('/<int:person_id>')
@requiere_permiso_api('comida_show')
def buscar_por_dni(person_id):
   """
    Obtiene el detalle de las comidas de un empleado específico según su identificador y una fecha.

    Valida la existencia del personal a partir del ID provisto y procesa la fecha de consulta 
    (utilizando la fecha actual por defecto si no se especifica en los parámetros de la URL).

    Args:
        person_id (int): Identificador interno del personal que se desea consultar.

    Returns:
        Response: Respuesta JSON con el detalle de las comidas encontradas (200) 
        o un mensaje de error (400 o 500).
    """
   fecha = request.args.get('fecha')
   if not fecha:
        fecha = hoy_local()
   else:
        if isinstance(fecha, str):
            fecha = datetime.strptime(fecha, "%Y-%m-%d").date()
   validar_id(person_id)
   resultado= servicio.listar_comida_por_id_fecha(person_id,fecha)
   return jsonify(resultado), 200

@bp.errorhandler(ValueError) 
def error_datos(error):
    """
    Manejador de excepciones para errores de validación de datos.

    Args:
     Excepción capturada con el detalle del error.

    Returns:
        Response: Respuesta JSON con el mensaje descriptivo del error y código HTTP 400.
    """
    return jsonify({"error": str(error)}), 400

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    """
    Manejador de excepciones para errores relacionados con la base de datos.

    Args:
        Excepción de base de datos capturada.

    Returns:
        Response: Respuesta JSON indicando el fallo de conexión o consulta y código HTTP 500.
    """
    return jsonify(error=f"Error al conectarse con la base de datos: {str(error)}"), 500

@bp.errorhandler(Exception) 
def error_inesperado(error):
    """
    Manejador global de excepciones para cualquier error inesperado en el sistema.

    Args:
        Excepción general capturada.

    Returns:
        Response: Respuesta JSON indicando el fallo interno del sistema y código HTTP 500.
    """ 
    return jsonify(error=f"Error en el sistema: {str(error)}"), 500