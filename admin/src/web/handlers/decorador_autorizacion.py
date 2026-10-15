from flask import session, jsonify, g
from src.core.servicios import servicio_autorizacion
from functools import wraps # Fn que se ua para crear decoradores que preserven los metadatos de la fn original.
from werkzeug.exceptions import NotFound

'''
Para chequear que el usuario autenticado sea del Servicio de Alimentación. 
Y que solo se puede operar sobre pedidos que pertenezcan a su sector.
'''

servicio = servicio_autorizacion.ServicioAutorizacion()


def requiere_servicio_alimentacion(): 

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
                # Verifico que sea jds
                
                if not servicio.puede_operar(usuario_id):
                    return jsonify({"error": "No tenés permisos para realizar esta operación"}), 403
                
                
            except ValueError:
                return jsonify({"error": "No se pudo verificar el usuario."}), 403
            
            except Exception:
                return jsonify({"error": "Ocurrió un error interno del servidor."}), 500
            
            
            return func(*args, **kwargs)

                
        return wrapper
    
    return decorator
