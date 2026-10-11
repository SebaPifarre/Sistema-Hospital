from flask import Blueprint, request, jsonify
from core.servicios.servicio_usuarios import servicio_usuarios
from src.core.validaciones.validador_usuario import validador_usuario
from src.core.validaciones.utils import * 

# TODO: chequear imports y generar docstrings
# TODO: mejorar manejo de excepciones
bp = Blueprint("users", __name__, url_prefix="/api/users")

# @bp.get("/")
# def get_usuarios():
#    return jsonify(servicio_usuarios.obtener_usuarios)

@bp.get("/")
def get_usuarios():
    try:
        page = request.args.get('page', 1, type=int)  
        sort_by = request.args.get('sort_by', 'nombre')
        order = request.args.get('order', 'asc')  
        usuarios = servicio_usuarios.obtener_usuarios_paginados(page, sort_by, order) 
        # lista = usuario_schema.dump(usuarios.items, many=True)
        usuarios_lista = [u.to_dict() for u in usuarios]
        return jsonify({
            "total": usuarios.total,
            "pages": usuarios.pages,
            "current_page": usuarios.page,
            "usuarios": usuarios_lista
        }), 200
    except Exception as e:
        return jsonify({"error": f"Error al listar los usuarios: {str(e)}"}), 500

@bp.post("/")
def post_usuario():
    try:
        # (se asumen los datos enviados por JSON en formato de diccionario)
        datos = request.get_json()
        validar_JSON(datos)
        if datos is None:
            return jsonify(error="No se recibieron datos en formato JSON."), 400
        validador_usuario.validar_campos(datos)    
        servicio_usuarios.crear_usuario(datos)
        return jsonify(mensaje="Usuario creado exitosamente."), 201
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except Exception as e:
        return jsonify(error=f"Error en el sistema: {str(e)}"), 500

@bp.get("/<int:id_usuario>/")
def get_usuario(id_usuario):
    try:
        validador_usuario.validar_usuario(id_usuario)
        return jsonify(servicio_usuarios.obtener_usuario_id(id_usuario)), 200
    except KeyError as e:
        return jsonify(error=str(e)), 404
    except Exception as e:
            return jsonify(error=f"Error en el sistema: {str(e)}"), 500
    

# habria que validar que no sea admin ?
@bp.put("/<int:id_usuario>/")
def modificar_usuario(id_usuario):
    try:
        # (se asumen los datos enviados en formato de diccionario)
        datos = request.get_json()
        validar_JSON(datos)
        if datos is None:
            return jsonify({"error": "No se recibieron datos para actualizar."}), 400
        if (not datos['contrasenia']):
            validador_usuario.validar_act(datos)
        else:
            validador_usuario.validar_campos(datos)
        servicio_usuarios.actualizar_usuario(id_usuario, datos)
        return jsonify({"mensaje": "Usuario actualizado exitosamente."}), 200
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except Exception as e:
        return jsonify(error=f"Error al actualizar el usuario: {str(e)}"), 500


@bp.delete("/<int:id_usuario>/")
def eliminar_usuario(id_usuario):
    try:
        validador_usuario.validar_id(id_usuario)
        validador_usuario.validar_no_admin(id_usuario)
        validador_usuario.validar_eliminar(id_usuario)
        servicio_usuarios.eliminar_usuario(id_usuario)
        return jsonify(mensaje="Usuario eliminado correctamente."), 200
    except KeyError as e:
        return jsonify(error=str(e)), 404
    except PermissionError as e:
        return jsonify(error=str(e)), 403
    except Exception as e:
        return jsonify(error=f"Error en el sistema: {str(e)}"), 500
            
@bp.patch("/<int:id_usuario>/")
def bloquear_usuario(id_usuario):
    try:
        validador_usuario.validar_id
        validador_usuario.validar_no_admin
        servicio_usuarios.bloquear_usuario(id_usuario)
        return jsonify(mensaje="Usuario bloqueado exitosamente."), 200
    except KeyError as e:
        return jsonify(error=str(e)), 404
    except PermissionError as e:
        return jsonify(mensaje=str(e)), 403
    except Exception as e:
        return jsonify(error=f"Error en el sistema: {str(e)}"), 500
