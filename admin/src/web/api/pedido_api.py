from flask import Blueprint, g, request, jsonify, session
from src.core.servicios import servicio_pedidos
from src.web.schemas import pedido_schema
from src.core.validaciones.validador_pedido import validar_crear_pedido
from src.web.handlers.decorador_pedido import requiere_jefe_servicio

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
        return jsonify({"error": f"Ocurrió un error interno al listar los pedidos: {str(e)}"}), 500
    


@api_pedido_bp.route("", methods=["POST"])
@requiere_jefe_servicio()
def crear_pedido_api():
    try:
        usuario_id = session['user_id'] 
        # Obtener el sector asociado al usuario autenticado a partir de su usuario_id.
        sector_id  =  servicio.obtener_sector_por_usuario(usuario_id)

        if not servicio.puede_operar(usuario_id, sector_id):
            return jsonify({
                "error": "No tenés permisos para realizar esta operación"
            }), 403


        json_data = request.get_json()
        if not json_data:
            return jsonify({"error": "El cuerpo de la solicitud debe ser un JSON válido."}), 400
        
        datos = {
            # No recibo el sector ni el usuario, lo saco del usuario autenticado en el servicio.
            'periodicidad': json_data.get('periodicidad'),
            'fecha_inicio': json_data.get('fecha_inicio'),
            'fecha_fin': json_data.get('fecha_fin'),
            # Se recibe por tipo de comida la lista de personas incluidas.
            'personas_desayuno': json_data.get('personas_desayuno', []),
            'personas_almuerzo': json_data.get('personas_almuerzo', []),
            'personas_merienda': json_data.get('personas_merienda', []),
            'personas_cena': json_data.get('personas_cena', [])
        }

        validar_crear_pedido(datos)
        servicio.crear_pedido(datos)
        return jsonify({"message": "Pedido creado exitosamente."}), 201
    
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500



@api_pedido_bp.route("/<int:pedido_id>", methods=["GET"])
@requiere_jefe_servicio(pedido_id_param = "pedido_id")
def obtener_pedido(pedido_id):
    try:
       # Chequeo que el usuario pueda operar antes que nada:
        usuario_id = session['user_id'] 
        # Obtener el sector asociado al usuario autenticado a partir de su usuario_id.
        sector_id  =  servicio.obtener_sector_por_usuario(usuario_id)


        if not servicio.puede_operar(usuario_id, sector_id):
            return jsonify({
                "error": "No tenés permisos para realizar esta operación"
            }), 403


        pedido = servicio.obtener_pedido_por_id(pedido_id)
        return jsonify(pedido.to_dict()), 200
   
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 404
    except Exception as e:
        return jsonify({"error": f"Error al obtener el pedido: {str(e)}"}), 500
    


@api_pedido_bp.route("/<int:pedido_id>", methods=["DELETE"])
@requiere_jefe_servicio(pedido_id_param = "pedido_id")

def eliminar_pedido(pedido_id):
    try:
        # Chequeo que el usuario pueda operar antes que nada:
        usuario_id = session['user_id'] 
        # Obtener el sector asociado al usuario autenticado a partir de su usuario_id.
        sector_id  =  servicio.obtener_sector_por_usuario(usuario_id)


        if not servicio.puede_operar(usuario_id, sector_id):
            return jsonify({
                "error": "No tenés permisos para realizar esta operación"
            }), 403
        
        servicio.eliminar_log_pedido(pedido_id)
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 404

