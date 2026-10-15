from flask import Blueprint, g, request, jsonify, session
from src.core.servicios import servicio_autorizacion
from src.web.handlers.decorador_autorizacion import requiere_servicio_alimentacion
from werkzeug.exceptions import Conflict, HTTPException
from flask import current_app
from datetime import date


from src.core.servicios.paginacion_service import Paginacion_Service


api_autorizacion_bp = Blueprint("api_autorizacion", __name__, url_prefix="/api/authorizations")

paginacion = Paginacion_Service() # paginacion es la instancia de Paginacion_Service

servicio = servicio_autorizacion.ServicioAutorizacion()

POR_PAGINA = paginacion.obtener_paginacion()


@api_autorizacion_bp.route("", methods=["GET"])
@requiere_servicio_alimentacion() 
def listar_pedidos_pendientes_autorizados():
    #filtros por query — rango de fechas -> solo con datos.
    # , sector,
    #  tipo de comida, tipo de menú, 
    # estado (confirmado/autorizado/rechazado); 
    # paginación

    inicio = request.args.get("fecha_inicio")
    fin = request.args.get("fecha_fin")
    estado = request.args.get("estado")
    tipo_comida = request.args.get("tipo_comida")
    tipo_menu =  request.args.get("tipo_menu")
    sector = request.args.get("sector")
    
    pagina = max(request.args.get("pagina", 1, type=int), 1) # Para agarrar como base la página 1 al ppio.
    
    # Verifico que haya al menos un filtro.
    if not any([inicio, fin, estado, tipo_comida, tipo_menu, sector]):
        return jsonify({
            "error": "Debe proporcionar al menos un filtro de búsqueda."
        }), 400


    try:
        # Validar rango de fechas
        if inicio:
            inicio = date.fromisoformat(inicio) # date.fromisoformat() pq los parámetros de la URL llegan como cadenas de texto.

        if fin:
            fin = date.fromisoformat(fin)

        if inicio and fin and inicio > fin:
            return jsonify({
                "error": "La fecha de inicio no puede superar la fecha de fin."
            }), 400
        
        ''' 
        resultados va a tener el formato: 
        resultados = [
            {   pedido_id,
                fecha_inicio,
                fecha_fin,
                estado,
                sector,
                solicitudes (desplegable),
                 
                cant_pedido_desayuno: 
                cant_autorizado_desayuno: (si hay)
                 
                cant_pedido_merienda: 
                cant_autorizado_merienda: (si hay)
                
                cant_pedido_almuerzo: 
                cant_autorizado_almuerzo: (si hay)
                
                cant_pedido_cena: 
                cant_autorizado_cena: (si hay)
            }
            {
                mismo pero para otro pedido
            }
        ]
        '''

        resultados = servicio.listar_pedidos(inicio, fin, estado, tipo_comida, tipo_menu, sector, pagina, POR_PAGINA)

        '''if resultados.pedidos.length == 0:


            // Mostrar mensaje: "No hay pedidos registrados en este período."
        '''
        
        #jsonificar resultados.
        return jsonify(resultados), 200
    
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
        

    except Exception as e:
        current_app.logger.exception(
            "Error inesperado al listar pedidos.",
        )
        
        return jsonify({"error": f"Ocurrió un error interno al listar los pedidos."}), 500
    


@api_autorizacion_bp.route("/<int:pedido_id>", methods=["GET"])
@requiere_servicio_alimentacion()
def obtener_detalle(pedido_id):
    pass

@api_autorizacion_bp.route("/<int:pedido_id>", methods=["PUT"])
@requiere_servicio_alimentacion()
def autorizar_pedido(pedido_id):
    pass

@api_autorizacion_bp.route("/<int:pedido_id>", methods=["POST"])
@requiere_servicio_alimentacion()
def rechazar_pedido(pedido_id):
    pass
