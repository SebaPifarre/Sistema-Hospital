
from flask import Blueprint, request, jsonify
from src.core.servicios.usuario_servicio import usuario_servicio
from src.core.schemas import usuario_schema
from src.core.validaciones.validador_usuario import validar_campos, validar_act


api_usuarios_bp = Blueprint("api_usuarios", __name__, url_prefix="/api/usuarios")
servicio = usuario_servicio()
@api_usuarios_bp.route("/", methods=['GET'])
def listar_usuarios_api():
    try:
        page = request.args.get('page', 1, type=int)  
        sort_by = request.args.get('sort_by', 'nombre')
        order = request.args.get('order', 'asc')  
        usuarios = servicio.obtener_usuarios_paginados(page, sort_by, order) 
        usuarios_lista = usuario_schema.dump(usuarios.items, many=True)
        
        return jsonify({
            "total": usuarios.total,
            "pages": usuarios.pages,
            "current_page": usuarios.page,
            "usuarios": usuarios_lista
        }), 200

    except Exception as e:
        return jsonify({"error": f"Error al listar los usuarios: {str(e)}"}), 500


@api_usuarios_bp.route("/", methods=['POST'])
def crear_usuario_api():
    try:
        json_data = request.get_json()
        if not json_data:
            return jsonify({"error": "No se recibieron datos en formato JSON."}), 400
            
        datos = {
            'correo_electronico': json_data.get('correo_electronico'),
            'dni': json_data.get('dni'),
            'nombre': json_data.get('nombre'),
            'apellido': json_data.get('apellido'),
            'contrasenia': json_data.get('contrasenia'),
            'role_id': json_data.get('role_id'),
            'sector_id': json_data.get('sector_id'),
            'activo': json_data.get('activo', True)
        }
        
        validar_campos(datos)    
        servicio.crear_usuario(datos)
        return jsonify({"mensaje": "Usuario creado exitosamente."}), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Error en el sistema: {str(e)}"}), 500


@api_usuarios_bp.route("/<int:usuario_id>", methods=['GET'])
def detalle_usuario_api(usuario_id):
    try:
        usuario = servicio.obtener_usuario_id(usuario_id)
        usuario_data = usuario_schema.dump(usuario)
        return jsonify(usuario_data), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": f"Error al obtener el usuario: {str(e)}"}), 500


@api_usuarios_bp.route("/<int:usuario_id>", methods=['PUT'])
def actualizar_usuario_api(usuario_id):
    try:
        json_data = request.get_json()
        if not json_data:
            return jsonify({"error": "No se recibieron datos para actualizar."}), 400

        datos = {
            'correo_electronico': json_data.get('correo_electronico'),
            'dni': json_data.get('dni'),
            'nombre': json_data.get('nombre'),
            'apellido': json_data.get('apellido'),
            'contrasenia': json_data.get('contrasenia'),
            'role_id': json_data.get('role_id'),
            'sector_id': json_data.get('sector_id'),
            'activo': json_data.get('activo', True)
        }
        if (not datos['contrasenia']):
            validar_act(datos)
        else:
            validar_campos(datos)
        servicio.actualizar_usuario(usuario_id, datos)
        return jsonify({"mensaje": "Usuario actualizado exitosamente."}), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Error al actualizar el usuario: {str(e)}"}), 500

@api_usuarios_bp.route("/<int:usuario_id>", methods=['PUT'])
def bloquear_usuario_api(usuario_id):
    try:
        servicio.bloquear_usuario(usuario_id)
        return jsonify({"mensaje": "Usuario bloqueado exitosamente."}), 204
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Error interno: {str(e)}"}), 500

@api_usuarios_bp.route("/<int:usuario_id>", methods=['PUT'])
def eliminar_usuario_api(usuario_id):
    try:
     servicio.bloquear_usuario(usuario_id)
     return jsonify({"mensaje": "Usuario eliminado exitosamente."}), 204
    except ValueError as e:
         return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Error interno: {str(e)}"}), 500