from datetime import date
from flask import Blueprint, request, jsonify, session, current_app
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from werkzeug.exceptions import HTTPException, BadRequest, Conflict
from src.core.database import db
from src.core.servicios.servicio_entregas import servicio_entregas
from src.core.validaciones.validador_entregas import validador_entrega
from src.core.validaciones.utils import validar_JSON
from src.core.utils.hora_local import hoy_local
from src.web.api.auth import requiere_permiso_api
from flask import g


# TODO: revisar como se guardan las fechas y estandarizarlo para usar la hora local
# y seguir el mismo formato del resto del proyecto

# TODO: Nuevo contrato del POST: personas, id_tipo_comida y el responsable 
# (person_id o dni + nombre + apellido del tercero). Se eliminan id_menu
#  e id_sector de la entrada, y si el cliente los manda se ignoran.
# TODO: Modelo Entrega: quitar id_menu y id_sector (o hacerlos nulos),
#  dejar id_responsable como nulo y agregar responsable_dni, responsable_nombre 
# y responsable_apellido para el tercero. Recrear la base.
# TODO: Validación del responsable: obligatorio si hay más de una persona; 
# con una sola, esa persona es el responsable por defecto; el person_id tiene 
# que estar entre las incluidas; el DNI del tercero con formato válido (400)

bp = Blueprint("api_deliveries", __name__, url_prefix="/deliveries")

ROL_SECTOR_COMEDOR = "Sector Comedor"

# ahora responsable agrupa los datos del personal o del 3ro que retira
CAMPOS_ENTREGA = ("id_tipo_comida", "personas", "responsable", "usuario_que_entrega")
POR_PAGINA_DEFECTO = 25
POR_PAGINA_MAXIMO = 50

@bp.get("/")
@requiere_permiso_api("delivery_index")
def get_entregas():
    """
    Obtiene un listado paginado de entregas.

    Permite filtrar por fecha, sector y tipo de comida mediante
    parámetros de consulta. Si no se indica una fecha, se muestran
    las entregas del día actual. El Sector Comedor ve solo las entregas
    que registró él; el Servicio de Alimentación ve todas. Las entregas
    anuladas no se listan, salvo que se mande incluir_anuladas=true.

    Returns:
        Response: Respuesta JSON con las entregas paginadas (200)
        o un mensaje de error (400).
    """
    # evito que lleguen valores <= 0 o demasiado altos
    page = max(request.args.get('page', 1, type=int), 1)
    por_pagina = min(max(request.args.get('por_pagina', POR_PAGINA_DEFECTO, type=int), 1), POR_PAGINA_MAXIMO)
    
    filtros = {
        # si no se ingresa una fecha muestro el día de hoy ? muestro todas?
        "fecha": leer_fecha("fecha") or hoy_local(),
        "id_sector": request.args.get("id_sector", type=int),
        "tipo_comida_id": request.args.get("tipo_comida_id", type=int),
        # el Sector Comedor solo ve las propias; el Servicio de Alimentación (reportes) ve todas
        "usuario_que_entrega": None if ve_todas_las_entregas() else usuario_actual_id(),
        "incluir_anuladas": request.args.get("incluir_anuladas") == "true",
    }
    entregas, total = servicio_entregas.obtener_entregas_paginadas(filtros, page, por_pagina)

    return jsonify({
        "total": total,
        "page": page,
        "por_pagina": por_pagina,
        "entregas": [e.to_dict() for e in entregas]
    }), 200


@bp.post("/")
@requiere_permiso_api("delivery_new")
def post_entrega():
    """
    Registra una nueva entrega de comidas.

    Recibe los datos de la entrega en formato JSON, valida su estructura,
    que cada persona tenga una solicitud nominada autorizada para el día
    y que todavía no haya retirado su comida, y delega al servicio
    la creación de la entrega.

    El usuario que entrega se obtiene del contexto de autenticación,
    evitando que el cliente pueda registrar entregas a nombre de otro usuario.

    Returns:
        Response: Respuesta JSON con los datos de la entrega creada (201)
        o un mensaje de error (400 o 409).
    """
    datos = request.get_json()
    validar_JSON(datos)
    datos["usuario_que_entrega"] = usuario_actual_id()
    datos = {k: v for k, v in datos.items() if k in CAMPOS_ENTREGA}    # descarto lo que no corresponda
    datos["fecha"] = hoy_local() 
    validador_entrega.validar_campos(datos)
    validador_entrega.validar_responsable(datos)
    validador_entrega.validar_autorizaciones(datos)
    validador_entrega.validar_no_entregadas(datos)

    # el servicio completa fecha y hora, y registra todas las personas en una sola operacion
    entrega = servicio_entregas.registrar_entrega(datos, usuario_actual_id())
    return jsonify(mensaje="Entrega registrada exitosamente.", data=entrega.to_dict()), 201


@bp.get("/config/")
@requiere_permiso_api("delivery_new")
def get_config_entregas():
    """
    Devuelve los límites que tiene que respetar quien registra entregas.

    Hoy es la cantidad máxima de personas por entrega (MAX_PERSONAS_POR_ENTREGA), para que
    el kiosco la conozca y avise antes de enviar. Quien la hace cumplir es el servidor.

    Returns:
        Response: Respuesta JSON con max_personas (200).
    """
    return jsonify(max_personas=current_app.config.get("MAX_PERSONAS_POR_ENTREGA", 20)), 200


@bp.get("/summary/")
@requiere_permiso_api("delivery_summary")
def get_resumen():
    """
    Obtiene el resumen entre comidas autorizadas y entregadas.

    Permite filtrar por fecha, tipo de comida y sector mediante
    parámetros de consulta. Si no se indica fecha ni tipo de comida,
    se utiliza el día en curso.

    Returns:
        Response: Respuesta JSON con los totales de comidas autorizadas
        y entregadas por tipo de comida y menú (200)
        o un mensaje de error (400).
    """
    fecha = leer_fecha("fecha")
    tipo_comida_id = request.args.get("tipo_comida_id", type=int)
    id_sector = request.args.get("id_sector", type=int)    # opcional
    if fecha is None and tipo_comida_id is None:
        fecha = hoy_local()    # sin parametros: el dia en curso
    resumen = servicio_entregas.obtener_resumen(fecha, tipo_comida_id, id_sector)
    return jsonify(data=resumen), 200



@bp.get("/<int:delivery_id>/")
@requiere_permiso_api("delivery_show")
def get_entrega(delivery_id):
    """
    Obtiene el detalle de una entrega.

    Args:
        delivery_id: Identificador de la entrega que se desea consultar.

    Returns:
        Response: Respuesta JSON con los datos de la entrega (200)
        o un mensaje de error (404).
    """
    validador_entrega.validar_entrega(delivery_id)   
    return jsonify(data=servicio_entregas.obtener_entrega_id(delivery_id).to_dict()), 200



@bp.post("/<int:delivery_id>/cancel/")
@requiere_permiso_api("delivery_cancel")
def post_anular_entrega(delivery_id):
    """
    Anula una entrega cargada por error (por ejemplo, un DNI equivocado).

    No la borra: queda marcada como anulada, con quién y cuándo, y las comidas vuelven a
    quedar pendientes de entrega. Solo la puede anular quien la registró, el mismo día.

    Args:
        delivery_id: Identificador de la entrega que se desea anular.

    Returns:
        Response: Respuesta JSON con la entrega anulada (200) o un mensaje de error
        (403 si la registró otro usuario, 404 si no existe, 409 si ya estaba anulada
        o no es de hoy).
    """
    validador_entrega.validar_entrega(delivery_id)
    entrega = servicio_entregas.obtener_entrega_id(delivery_id)
    validador_entrega.validar_anulable(entrega, g.usuario)
    entrega = servicio_entregas.anular_entrega(entrega, usuario_actual_id())
    return jsonify(mensaje="Entrega anulada.", data=entrega.to_dict()), 200


@bp.errorhandler(HTTPException)    # NotFound, BadRequest, UnprocessableEntity, Conflict, Forbidden, etc.
def error_http(error):
    """
    Manejador de excepciones para errores HTTP.

    Captura los errores lanzados por las validaciones
    (NotFound, BadRequest, UnprocessableEntity, Conflict, Forbidden, etc.).

    Args:
        Excepción HTTP capturada con el detalle del error.

    Returns:
        Response: Respuesta JSON con el detalle del error y su código HTTP.
    """
    return responder_error(error.description, error.code, error.name, getattr(error, "campo", None),
                           getattr(error, "personas_afectadas", None))

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    """
    Manejador de excepciones para errores relacionados con la base de datos.

    Args:
        Excepción de base de datos capturada.

    Returns:
        Response: Respuesta JSON con el mensaje descriptivo del error y código HTTP 500.
    """
    return responder_error(f"Error al conectarse con la base de datos. {str(error)}", 500, "Internal Server Error")


@bp.errorhandler(Exception)
def error_inesperado(error):
    """
    Manejador global de excepciones para cualquier error inesperado en el sistema.

    Args:
        Excepción general capturada.

    Returns:
        Response: Respuesta JSON indicando el fallo del sistema y código HTTP 500.
    """
    return responder_error(f"Error en el sistema. {str(error)}", 500, "Internal Server Error")


def responder_error(mensaje, codigo, nombre=None, campo=None, por_persona=None):
    """
    Deshace los cambios pendientes de la sesión y arma la respuesta de error.

    Sigue el formato del resto de la API ({"error", "detalle"}). Cuando el error
    afecta a varias personas, el mensaje es una lista: "detalle" las une en un solo
    texto (el que muestra el cliente HTTP del portal) y "errores" conserva la lista,
    una línea por persona y comida, para que la pantalla las muestre por separado.

    Args:
        mensaje (str | list): Detalle del error.
        codigo (int): Código HTTP de la respuesta.
        nombre (str | None): Nombre del error HTTP (por ejemplo "Conflict").
        campo (str | None): Dato inválido, si el error lo informa.
        por_persona (list[dict] | None): Las personas afectadas, {"person_id", "mensaje"} cada una,
            para que la pantalla marque a quién corresponde cada error.

    Returns:
        Response: Respuesta JSON con el error y el código indicado.
    """
    db.session.rollback()
    cuerpo = {"error": nombre or "Error"}
    if isinstance(mensaje, (list, tuple)):
        cuerpo["errores"] = [str(m).strip() for m in mensaje]
        cuerpo["detalle"] = " ".join(cuerpo["errores"])
    else:
        cuerpo["detalle"] = str(mensaje)
    if campo:
        cuerpo["campo"] = campo
    if por_persona:
        cuerpo["errores_por_persona"] = por_persona
    return jsonify(cuerpo), codigo


# metodos

def leer_fecha(nombre):
    """
    Lee un parámetro de consulta con formato de fecha.

    Args:
        nombre (str): Nombre del parámetro en la URL.

    Returns:
        date | None: La fecha leída o None si no se envió el parámetro.

    Raises:
        BadRequest: Si la fecha no cumple con el formato 'YYYY-MM-DD'.
    """
    # lee un parametro de fecha en formato AAAA-MM-DD; devuelve None si no viene
    valor = request.args.get(nombre)
    if not valor:
        return None
    try:
        return date.fromisoformat(valor)
    except ValueError:
        raise BadRequest(f"El parámetro '{nombre}' debe tener formato AAAA-MM-DD.")

def usuario_actual_id():
    """
    Obtiene el identificador del usuario autenticado.

    Returns:
        int: ID del usuario guardado en g por el decorador de autenticación.
    """
    return g.usuario.id

def ve_todas_las_entregas():
    """
    Verifica si el usuario autenticado puede consultar todas las entregas.

    El Servicio de Alimentación puede ver todas las entregas para sus
    reportes, mientras que el Sector Comedor solo ve las propias.

    Returns:
        booleano: False si el usuario es del Sector Comedor, True en caso contrario.
    """
    # Servicio de Alimentacion (reportes) ve todas; Sector Comedor solo las propias
    return g.usuario.tipo_usuario.rol != ROL_SECTOR_COMEDOR
