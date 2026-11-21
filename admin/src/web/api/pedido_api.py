from flask import Blueprint, g, request, jsonify, session
from src.web.api.auth import requiere_permiso_api

from src.core.servicios import servicio_pedidos
from src.core.validaciones.validador_pedido import validar_datos_pedido
from src.web.handlers.decorador_pedido import requiere_jefe_servicio
from werkzeug.exceptions import Conflict, HTTPException
from flask import current_app
from datetime import datetime

from src.core.servicios.servicio_permisos_operacion import ServicioPermisosOperacion
from src.core.servicios.servicio_roles import servicio_roles

from src.core.servicios.servicio_tipo_comida import ServicioTipoComida



api_pedido_bp = Blueprint("api_pedido", __name__, url_prefix="/requests")

servicio = servicio_pedidos.ServicioPedido()
servicio_permisos = ServicioPermisosOperacion()

def _token_operacion():
    """Lee el permiso del header separado del JWT y del token CSRF."""
    return request.headers.get("X-Pedido-Permiso", "")

@api_pedido_bp.route("/tipos-comida", methods=["GET"])
@requiere_permiso_api("pedido_index")
@requiere_jefe_servicio()
def listar_tipos_comida_pedidos():
    """
    Obtiene los tipos de comida disponibles para filtrar pedidos.

    Permite al Jefe de Servicio consultar los identificadores
    y nombres de los tipos de comida, sin otorgarle permisos
    sobre las operaciones del Servicio de Alimentación.

    Returns:
        Response: JSON con los tipos de comida disponibles (200).
    """

    tipos = ServicioTipoComida.get_all_tipos_de_comida()

    return jsonify([
        {
            "id": tipo.id,
            "nombre": tipo.tipo
        }
        for tipo in tipos
    ]), 200


@api_pedido_bp.route('/operation-permits', methods=['POST'])
@requiere_permiso_api('pedido_index')
@requiere_jefe_servicio()
def abrir_operacion_pedido():
    """Emite un permiso para un formulario abierto antes del horario de corte."""
    print("ENTRÉ AL ENDPOINT DE PERMISOS")
    
    datos = request.get_json(silent=True) or {}
    operacion = datos.get('operacion')

    permiso_necesario = {
        'crear': 'pedido_new',
        'modificar': 'pedido_update',
        'eliminar': 'pedido_destroy'
    }.get(operacion)

    if permiso_necesario is None:
        return jsonify({'error': 'Operación no válida.'}), 400

    from werkzeug.exceptions import Forbidden

    if not servicio_roles.rol_tiene_permisos(
        g.usuario.rol_id,
        [permiso_necesario]
    ):
        raise Forbidden(
            'No tiene permisos para realizar esta operación.'
        )

    permiso = servicio_permisos.crear_permiso(
        g.usuario_id,
        operacion,
        pedido_id=datos.get('pedido_id')
    )

    return jsonify({
        'token': permiso.token,
        'operacion': permiso.operacion,
        'fecha_corte': permiso.fecha_corte.isoformat(),
        'fecha_vencimiento': permiso.fecha_vencimiento.isoformat(),
        'fecha_apertura': permiso.fecha_apertura.isoformat()
    }), 201



@api_pedido_bp.route('/operation-permits/<token>', methods=['DELETE'])
@requiere_permiso_api('pedido_index')
@requiere_jefe_servicio()
def cancelar_operacion_pedido(token):
    """Invalida la autorización cuando el usuario abandona su formulario."""

    servicio_permisos.cancelar_permiso(
        token,
        g.usuario_id
    )

    return '', 204




def _leer_fecha(param):
    """
    Lee una fecha opcional de la URL en formato YYYY-MM-DD.
    """
    valor = request.args.get(param)

    if valor is None or valor == "":
        return None

    try:
        return datetime.strptime(valor, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(
            f"{param} debe tener el formato YYYY-MM-DD."
        )


def _leer_entero_positivo(param):
    """
    Lee un entero positivo opcional de la URL.
    """
    valor = request.args.get(param)

    if valor is None or valor == "":
        return None

    try:
        numero = int(valor)
    except (ValueError, TypeError):
        raise ValueError(
            f"{param} debe ser un número entero válido."
        )

    if numero <= 0:
        raise ValueError(
            f"{param} debe ser mayor que cero."
        )

    return numero


@api_pedido_bp.route("", methods=["GET"])
@requiere_permiso_api("pedido_index")
@requiere_jefe_servicio()
def listar_pedidos():
    """
    Obtiene los pedidos paginados del sector del Jefe de Servicio.

    Permite filtrar por rango de fechas, tipo de comida,
    tipo de menú y estado.

    El sector se obtiene del usuario autenticado.

    Returns:
        Response: JSON con los pedidos paginados (200)
        o un mensaje de error (400 o 500).
    """

    try:
        page = _leer_entero_positivo("page") # Agarro la página que el usuario quiere ver.

        if page is None: 
            page = 1


        # Ordenamiento x default 

        sort_by = request.args.get(
            "sort by",
            default="fecha_inicio",
            type=str
        )

        order = request.args.get(
            "order",
            default="asc",
            type=str
        )

        # Filtros
        fecha_desde = _leer_fecha("fecha_desde")
        fecha_hasta = _leer_fecha("fecha_hasta")

        tipo_comida = _leer_entero_positivo("tipo_comida")
        tipo_menu = _leer_entero_positivo("tipo_menu")

        estado = request.args.get("estado", type=str)

        if estado is not None:
            estado = estado.strip().casefold() or None

        pedidos = servicio.obtener_pedidos_paginados(
            page=page,
            sort_by=sort_by,
            order=order,
            sector_id=g.sector_id,
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
            tipo_comida=tipo_comida,
            tipo_menu=tipo_menu,
            estado=estado
        )

        return jsonify({
            "pages": pedidos.pages,
            "current_page": pedidos.page,
            "total": pedidos.total,
            "pedidos": [
                pedido.to_dict()
                for pedido in pedidos.items
            ]
        }), 200

    
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
        
    except Exception as e:
        current_app.logger.exception(
            "Error inesperado al listar pedidos. Sector: %s",
            g.sector_id
        )
        
        return jsonify({"error": f"Ocurrió un error interno al listar los pedidos: {str(e)}"}), 500
    


@api_pedido_bp.route("", methods=["POST"])
@requiere_permiso_api("pedido_new")
@requiere_jefe_servicio()
def crear_pedido_api():
    """
    Registra un nuevo pedido de comidas para el sector del Jefe de Servicio.

    Recibe los datos del pedido en formato JSON, valida su estructura
    y delega al servicio la creación del pedido y sus solicitudes nominadas.

    El usuario y el sector se obtienen del contexto de autenticación,
    evitando que el cliente pueda asignar pedidos a otros sectores.

    Returns:
        Response: Respuesta JSON con el ID del pedido creado (201)
        o un mensaje de error (400, 403, 404, 409 o 500).
    """

    try:
        json_data = request.get_json(silent=True)

        # Valido y normalizo el JSON.
        datos = validar_datos_pedido(json_data)

        pedidos = servicio.crear_pedido(
            usuario_id = g.usuario_id,
            sector_id = g.sector_id,
            datos = datos,
            permiso_token = _token_operacion()
        )

        return jsonify({
            "message": "Pedidos creados exitosamente.",
            "pedidos": [
                {
                    "id": pedido.id,
                    "fecha": pedido.fecha_inicio.isoformat()
                }
                for pedido in pedidos
            ]
        }), 201
    
    except HTTPException as e: # HTTPException captura excepciones tipo Conflict (409), Forbidden (403), NotFound (404)
        if isinstance(e, Conflict) and hasattr(e, "conflictos"):
            return jsonify({
                "error": "PEDIDOS_EXISTENTES",
                "detalle": e.description,
                "conflictos": e.conflictos
            }), 409
        return jsonify({"error": e.description}), e.code
        
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    
    except Exception as e:
        current_app.logger.exception(
            "Error inesperado al crear un pedido. Usuario: %s",
            g.usuario_id
        )

        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500



@api_pedido_bp.route("/<int:pedido_id>", methods=["GET"])
@requiere_permiso_api("pedido_show")
@requiere_jefe_servicio(pedido_id_param = "pedido_id")
def obtener_pedido(pedido_id):
    """
    Obtiene el detalle de un pedido perteneciente al sector del usuario.

    Recupera el pedido previamente validado por el decorador de
    autorización y devuelve sus datos y solicitudes nominadas.

    Solo permite consultar pedidos correspondientes al sector
    del Jefe de Servicio autenticado.

    Args:
        pedido_id (int): Identificador del pedido que se desea consultar.

    Returns:
        Response: Respuesta JSON con los datos del pedido (200)
        o un mensaje de error (500).

    Notes:
        El decorador gestiona los errores de autenticación,
        permisos y existencia del pedido.
    """

    try:
        pedido = g.pedido
        return jsonify(pedido.to_dict_detalle()), 200
   
    except Exception as e:
        current_app.logger.exception(
            "Error inesperado al obtener el pedido %s",
            pedido_id
        )
        
        return jsonify({"error": f"Ocurrió un error interno al obtener el pedido"}), 500
    


@api_pedido_bp.route("/<int:pedido_id>", methods=["DELETE"])
@requiere_permiso_api("pedido_destroy")
@requiere_jefe_servicio(pedido_id_param = "pedido_id")
def eliminar_pedido(pedido_id):
    """
    Elimina un pedido perteneciente al sector del Jefe de Servicio.

    Recupera el pedido validado por el decorador y delega al servicio
    su eliminación, aplicando las restricciones correspondientes
    al estado del pedido.

    Solo permite eliminar pedidos que todavía no hayan sido
    autorizados o rechazados por el Servicio de Alimentación.

    Args:
        pedido_id (int): Identificador del pedido que se desea eliminar.

    Returns:
        Response: Respuesta vacía (204) si la eliminación es exitosa,
        o un mensaje de error (403, 404, 409 o 500).
    """

    try:
        pedido = g.pedido
        servicio.eliminar_log_pedido(pedido, usuario_id=g.usuario_id, permiso_token=_token_operacion())

        return "", 204 # Salida: confirmación vacía. 204 es como un okay sin content.

    except HTTPException as e:
        return jsonify({"error": e.description}), e.code

    except Exception:
        current_app.logger.exception(
            "Error inesperado al eliminar el pedido %s",
            pedido_id
        )
        
        return jsonify({"error":"Ocurrió un error interno al eliminar el pedido."}), 500


@api_pedido_bp.route("/<int:pedido_id>", methods=["PUT"])
@requiere_permiso_api("pedido_update")
@requiere_jefe_servicio(pedido_id_param = "pedido_id")
def modificar_pedido(pedido_id):
    """
    Modifica un pedido existente del sector del Jefe de Servicio.

    Recibe los nuevos datos del pedido en formato JSON, valida su
    estructura y delega al servicio la actualización del pedido
    y sus solicitudes nominadas.

    Solo permite modificar pedidos en estado confirmado.
    La operación está restringida al sector del usuario autenticado.

    Args:
        pedido_id (int): Identificador del pedido que se desea modificar.

    Returns:
        Response: Respuesta JSON con el pedido actualizado (200)
        o un mensaje de error (400, 403, 404, 409 o 500).
    """

    try: 
        json_data = request.get_json(silent=True)

        # Valido y normalizo el JSON.
        datos = validar_datos_pedido(json_data)

        pedido = servicio.modificar_pedido(
            pedido = g.pedido,
            usuario_id = g.usuario_id,
            sector_id = g.sector_id,
            datos = datos, 
            permiso_token = _token_operacion()
        )

        return jsonify({
            "message": "Pedido modificado exitosamente.",
            "pedido": pedido.to_dict()
        }), 200
    

    except HTTPException as e:
        return jsonify({"error": e.description}), e.code

    
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    
    except Exception as e:
        current_app.logger.exception(
            "Error inesperado al modificar el pedido %s. Usuario: %s",
            pedido_id,
            g.usuario_id
        )
        
        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500