from flask import session, jsonify, g
from src.core.servicios import servicio_pedidos
from functools import wraps # Fn que se ua para crear decoradores que preserven los metadatos de la fn original.
from werkzeug.exceptions import NotFound
from flask import current_app
from werkzeug.exceptions import HTTPException

'''
Para chequear que el usuario autenticado sea un jds.
Y que solo se puede operar sobre pedidos que pertenezcan a su sector.
'''

servicio = servicio_pedidos.ServicioPedido()

def requiere_jefe_servicio(pedido_id_param = None): 
    """
    Crea un decorador que restringe el acceso al Jefe de Servicio.

    Verifica que el usuario esté autenticado y tenga el rol requerido
    antes de ejecutar el endpoint protegido.

    Returns:
        callable: Decorador que protege una función de vista.

    Respuestas de error:
        401: Si el usuario no está autenticado.
        403: Si el usuario no tiene el rol requerido.
    """

    # func es una var que contiene una funcion.
    def decorator(func): 
        """Recibe y devuelve una versión protegida de la función original."""

        @wraps(func)
        def wrapper(*args, **kwargs): 
            """Verifica los permisos antes de ejecutar la función protegida."""
            
            # *args ->  todo lo que se pasa sin nombre queda en args como tupla. Se accede por posición (args[0]).
            # **kwargs -> todo lo que se pasa con la forma nombre=valor queda en kwargs como diccionario. Se accede por clave (kwargs["nombre"]).

            #usuario_id = session.get('user_id')

            try:
                # g.usuario lo deja requiere_permiso_api (tiene que ir por fuera de este decorador).
                # Guardamos los datos para que los use la vista:
                g.usuario_id = g.usuario.id
                g.sector_id = g.usuario.sector_id

                # Tiene que ser Jefe de Servicio y pertenecer a un sector.
                if not servicio.puede_operar(g.usuario_id, g.sector_id):
                    return jsonify({"error": "No tenés permisos para realizar esta operación"}), 403



                # Si se mandó pedido_id, verifico que el pedido pertenezca al sector del usuario.
                if pedido_id_param is not None:
                    pedido_id = kwargs.get('pedido_id') or args[0]  # Obtengo el pedido_id de los argumentos de la función.

                    try:
                        pedido = servicio.obtener_pedido_por_id(pedido_id)
                    except NotFound as e:
                        return jsonify({"error": e.description}), 404

                    if pedido.id_sector != g.sector_id:
                        return jsonify({"error": "No tenés permisos para operar sobre este pedido"}), 403

                    g.pedido = pedido

                return func(*args, **kwargs)
                
            except ValueError:
                return jsonify({
                    "error": "No se pudo verificar el usuario o su sector."
                }), 403

            except HTTPException:
                raise

            except Exception:
                current_app.logger.exception(
                    "Error inesperado al operar sobre pedidos"
                )

                return jsonify({
                    "error": "Ocurrió un error interno del servidor."
                }), 500
        return wrapper
    
    return decorator
