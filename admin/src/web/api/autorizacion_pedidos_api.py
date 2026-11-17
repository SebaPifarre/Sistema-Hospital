from flask import Blueprint, g, request, jsonify
from src.web.api.auth import requiere_permiso_api

from src.core.servicios import servicio_autorizacion
from werkzeug.exceptions import NotFound, HTTPException
from flask import current_app
from datetime import date
from src.core.validaciones.validador_autorizacion_pedidos import validar_autorizacion, validar_rechazo


from src.core.servicios.paginacion_service import Paginacion_Service


api_autorizacion_bp = Blueprint("api_autorizacion", __name__, url_prefix="/authorizations")

paginacion = Paginacion_Service() # paginacion es la instancia de Paginacion_Service

servicio = servicio_autorizacion.ServicioAutorizacion()


@api_autorizacion_bp.route("", methods=["GET"])
@requiere_permiso_api("autorizacion_index")
def listar_pedidos_pendientes_autorizados():
    """
    Obtiene un listado paginado de p@sebedidos para el Servicio de Alimentación.

    Permite filtrar por rango de fechas, estado, sector, tipo de comida
    y tipo de menú. Devuelve los pedidos con sus solicitudes nominadas
    y las cantidades pedidas y autorizadas por separado.

    Requiere que se proporcione al menos un filtro de búsqueda.

    Returns:
        Response: Respuesta JSON con el listado paginado de pedidos (200)
        o un mensaje de error (400 o 500).
    """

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
        por_pagina = paginacion.obtener_paginacion().elementos_por_pagina

        # Validar y convertir los filtros numéricos.
        for nombre, valor in [
            ("sector", sector),
            ("tipo_comida", tipo_comida),
            ("tipo_menu", tipo_menu),
        ]:
            if valor is not None:
                try:
                    numero = int(valor)
                except (ValueError, TypeError):
                    raise ValueError(
                        f"El parámetro '{nombre}' debe ser un número entero válido."
                    )

                if numero <= 0:
                    raise ValueError(
                        f"El parámetro '{nombre}' debe ser un entero positivo."
                    )

                if nombre == "sector":
                    sector = numero
                elif nombre == "tipo_comida":
                    tipo_comida = numero
                else:
                    tipo_menu = numero

        resultados = servicio.listar_pedidos(inicio, fin, estado, tipo_comida, tipo_menu, sector, pagina, por_pagina)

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
@requiere_permiso_api("autorizacion_show")
def obtener_detalle(pedido_id):
    """
    Obtiene el detalle completo de un pedido para su autorización.

    Devuelve la información del pedido, sus solicitudes nominadas
    y las personas incluidas, junto con las cantidades pedidas y
    autorizadas discriminadas por tipo de comida y menú.

    Args:
        pedido_id (int): Identificador del pedido que se desea consultar.

    Returns:
        Response: Respuesta JSON con el detalle del pedido (200)
        o un mensaje de error (404 o 500).
    """

    # Se comprueba que pedido_id es un int mediante el <int:pedido_id> de la ruta.
    try:

        ''' Voy a retornar algo con la estructura:
        {
            "pedido_id": 15,
            "fecha_inicio": "2026-10-15",
            "fecha_fin": "2026-10-15",
            "estado": "autorizado",
            "sector": "Clínica Médica",

            "detalle": {
                "desayuno": {
                    "general": {
                        "cantidad_pedida": 2,
                        "cantidad_autorizada": 2
                    },
                    "vegetariano": {
                        "cantidad_pedida": 1,
                        "cantidad_autorizada": 0
                    }
                },
                "almuerzo": {
                    "general": {
                        "cantidad_pedida": 1,
                        "cantidad_autorizada": 1
                    },
                    "celiaco": {
                        "cantidad_pedida": 2,
                        "cantidad_autorizada": 1
                    }
                }
            },

            "solicitudes": [
                {
                    "solicitud_id": 1,
                    "id_personal": 23,
                    "nombre": "Ana",
                    "apellido": "García",
                    "tipo_comida": "Desayuno",
                    "tipo_menu": "General",
                    "estado": "Autorizado"
                }
            ]
        }'''

        pedido = servicio.obtener_detalle(pedido_id)
        return jsonify(pedido), 200
    
    except NotFound as nf:
        return jsonify({"error": nf.description}), 404
   
    except Exception as e:
        current_app.logger.exception(
            "Error inesperado al obtener el pedido %s",
            pedido_id
        )
        
        return jsonify({"error": f"Ocurrió un error interno al obtener el pedido"}), 500
    


    pass

@api_autorizacion_bp.route("/<int:pedido_id>", methods=["PUT"])
@requiere_permiso_api("autorizacion_update")
def autorizar_pedido(pedido_id):
    """
    Autoriza un pedido mediante la revisión de sus solicitudes nominadas.

    Recibe un listado de solicitudes indicando cuáles quedan autorizadas
    y cuáles rechazadas. Valida los datos recibidos y delega al servicio
    la actualización de los estados del pedido y sus solicitudes.

    Solo permite autorizar pedidos confirmados y requiere que al menos
    una solicitud quede autorizada.

    Args:
        pedido_id (int): Identificador del pedido que se desea autorizar.

    Returns:
        Response: Respuesta JSON con el pedido actualizado (200)
        o un mensaje de error (400, 404, 409 o 500).
    """
    
    try:
        datos = request.get_json(silent=True)

        solicitudes, ultima_modificacion = validar_autorizacion(datos)

        resultado = servicio.autorizar_pedido(
            pedido_id, solicitudes, ultima_modificacion, g.usuario.id
        )
        current_app.logger.info("Pedido %s autorizado por el usuario %s", pedido_id, g.usuario.id)

        return jsonify(resultado), 200
    
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400

    except HTTPException as e:
        return jsonify({
            "error": e.description
        }), e.code

    except Exception:
        current_app.logger.exception(
            "Error inesperado al autorizar el pedido %s",
            pedido_id
        )

        return jsonify({
            "error": "Ocurrió un error interno al autorizar el pedido."
        }), 500

@api_autorizacion_bp.route("/<int:pedido_id>/reject", methods=["POST"])
@requiere_permiso_api("autorizacion_reject")
def rechazar_pedido(pedido_id):
    """
    Rechaza completamente un pedido y sus solicitudes nominadas.

    Permite registrar opcionalmente un motivo de rechazo.
    La operación está restringida al Servicio de Alimentación.

    Args:
        pedido_id (int): Identificador del pedido que se desea rechazar.

    Returns:
        Response: Respuesta JSON con el pedido actualizado (200)
        o un mensaje de error (400, 404, 409 o 500).
    """
    
    try:
        # Obtengo los datos del body.
        datos = request.get_json(silent=True)

        motivo_rechazo = validar_rechazo(datos)

        # Rechazo el pedido.
        resultado = servicio.rechazar_pedido(pedido_id, motivo_rechazo)

        current_app.logger.info("Pedido %s rechazado por el usuario %s", pedido_id, g.usuario.id)

        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({
            "error": str(e)
        }), 400

    except HTTPException as e:
        return jsonify({
            "error": e.description
        }), e.code

    except Exception:
        current_app.logger.exception(
            "Error inesperado al rechazar el pedido %s",
            pedido_id
        )

        return jsonify({
            "error": "Ocurrió un error interno al rechazar el pedido."
        }), 500