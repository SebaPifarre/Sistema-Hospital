from flask import Blueprint, g, request, jsonify, session
from src.core.servicios import servicio_pedidos
from src.core.validaciones.validador_pedido import validar_datos_pedido
from src.web.handlers.decorador_pedido import requiere_jefe_servicio
from werkzeug.exceptions import Conflict, HTTPException
from flask import current_app
from sqlalchemy.exc import IntegrityError




api_pedido_bp = Blueprint("api_pedido", __name__, url_prefix="/api/requests")

servicio = servicio_pedidos.ServicioPedido

@api_pedido_bp.route("", methods=["GET"])
@requiere_jefe_servicio()
def listar_pedidos():
    try:
        page = request.args.get("page", default=1, type=int) # Agarro la página que el usuario quiere ver.
        sort_by = request.args.get('sort_by', default='fecha_inicio', type=str) # Agarro el campo por el que quiere ordenar.
        order = request.args.get('order', 'asc')
        pedidos = servicio.obtener_pedidos_paginados(page, sort_by, order, g.sector_id) # g.sector_id sale del decorador.
        # pipiripi

        # Construyo la respuesta JSON.
        ''' Ejemplo de respuesta:
                {
                    "pages": 3,
                    "current_page": 1,
                    "total": 60,
                    "pedidos": [
                        {
                            "id": 1,
                            "fecha_inicio": "2026-10-01",
                            "fecha_fin": "2026-10-05",
                            "estado": "pendiente"
                        },
                        {
                            "id": 2,
                            "fecha_inicio": "2026-10-03",
                            "fecha_fin": "2026-10-08",
                            "estado": "aprobado"
                        }
                    ]
                }
        '''
        return jsonify({
            "pages": pedidos.pages, # Cant total de páginas
            "current_page": pedidos.page, # Número de la página actual
            "total": pedidos.total, # Cant total de pedidos
            "pedidos": [pedido.to_dict() for pedido in pedidos.items] 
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
@requiere_jefe_servicio()
def crear_pedido_api():
    try:
        json_data = request.get_json(silent=True)

        # Valido y normalizo el JSON.
        datos = validar_datos_pedido(json_data)

        pedido = servicio.crear_pedido(
            usuario_id = g.usuario_id,
            sector_id = g.sector_id,
            datos = datos
        )

        return jsonify({
            "message": "Pedido creado exitosamente.",
            "id": pedido.id
        }), 201
    
    except HTTPException as e: # HTTPException captura excepciones tipo Conflict (409), Forbidden (403), NotFound (404)
        return jsonify({"error": e.description}), e.code
        
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    
    
    except IntegrityError:
        return jsonify({
            "error": "No se pudo crear el pedido debido a un conflicto de integridad."
        }), 500
    
    
    except Exception as e:
        current_app.logger.exception(
            "Error inesperado al crear un pedido. Usuario: %s",
            g.usuario_id
        )

        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500



@api_pedido_bp.route("/<int:pedido_id>", methods=["GET"])
@requiere_jefe_servicio(pedido_id_param = "pedido_id")
def obtener_pedido(pedido_id):
    try:
        pedido = g.pedido
        return jsonify(pedido.to_dict()), 200
   
    except Exception as e:
        current_app.logger.exception(
            "Error inesperado al obtener el pedido %s",
            pedido_id
        )
        
        return jsonify({"error": f"Ocurrió un error interno al obtener el pedido"}), 500
    


@api_pedido_bp.route("/<int:pedido_id>", methods=["DELETE"])
@requiere_jefe_servicio(pedido_id_param = "pedido_id")
def eliminar_pedido(pedido_id):
    try:
        pedido = g.pedido
        servicio.eliminar_log_pedido(pedido)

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
@requiere_jefe_servicio(pedido_id_param = "pedido_id")
def modificar_pedido(pedido_id):
    try: 
        json_data = request.get_json(silent=True)

        # Valido y normalizo el JSON.
        datos = validar_datos_pedido(json_data)

        pedido = servicio.modificar_pedido(
            pedido = g.pedido,
            usuario_id = g.usuario_id,
            sector_id = g.sector_id,
            datos = datos
        )

        return jsonify({
            "message": "Pedido modificado exitosamente.",
            "pedido": pedido
        }), 200
    

    except HTTPException as e:
        return jsonify({"error": e.description}), e.code

    except IntegrityError:
        return jsonify({
            "error": "No se pudo modificar el pedido debido a un conflicto de integridad."
        }), 500
    
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    
    except Exception as e:
        current_app.logger.exception(
            "Error inesperado al modificar el pedido %s. Usuario: %s",
            pedido_id,
            g.usuario_id
        )
        
        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500