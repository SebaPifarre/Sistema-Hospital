from flask import session, jsonify, g
from src.core.servicios import servicio_pedidos
from functools import wraps # Fn que se ua para crear decoradores que preserven los metadatos de la fn original.
from werkzeug.exceptions import NotFound
'''
Para chequear que el usuario autenticado sea un jds. 
Y que solo se puede operar sobre pedidos que pertenezcan a su sector.
'''

def requiere_jefe_servicio(pedido_id_param = None): # Esta fn sirve para configurar el decorador. Para que el decorador pueda utilizarse con diferentes configuraciones: para endpoints que operan sobre un sector en general y para endpoints que operan sobre un pedido específico.

    # func es una var que contiene una funcion.
    def decorator(func): # Recibe la fn original que queremos proteger (osea al endpoint que hay que asegurarse que solo se ejecute si el yser tiene los permisos necesarios.

        @wraps(func)
        def wrapper(*args, **kwargs): # Ejecuta comprobaciones antes de decidir si permite continuar.
            # *args ->  todo lo que se pasa sin nombre queda en args como tupla. Se accede por posición (args[0]).
            # **kwargs -> todo lo que se pasa con la forma nombre=valor queda en kwargs como diccionario. Se accede por clave (kwargs["nombre"]).

            usuario_id = session.get('user_id')

            if usuario_id is None: 
                return jsonify({"error": "Usuario no autenticado"}), 401
            
            try:
                # Obtener el sector del usuario.
                sector_id = servicio_pedidos.obtener_sector_por_usuario(usuario_id)

                # Verifico que sea jds
                if not servicio_pedidos.puede_operar(usuario_id, sector_id):
                    return jsonify({"error": "No tenés permisos para realizar esta operación"}), 403
                
                # Giardamos los datos para utilizarlos:
                g.usuario_id = usuario_id
                g.sector_id = sector_id
                

                # Si se mandó pedido_id, verifico que el pedido pertenezca al sector del usuario.
                if pedido_id_param is not None:
                    pedido_id = kwargs.get('pedido_id') or args[0]  # Obtengo el pedido_id de los argumentos de la función.

                    try:
                        pedido = servicio_pedidos.obtener_pedido_por_id(pedido_id) 
                    except NotFound as e:
                        return jsonify({"error": e.description}), 404
                   
                    if pedido.id_sector != sector_id:
                        return jsonify({"error": "No tenés permisos para operar sobre este pedido"}), 403
                    
                    g.pedido = pedido
                
                return func(*args, **kwargs)
                
            except ValueError:
                return jsonify({"error": "No se pudo verificar el usuario o su sector."}), 403
            
            except Exception:
                return jsonify({"error": "Ocurrió un error interno del servidor."}), 500
                
        return wrapper
    
    return decorator
