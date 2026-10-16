import logging
from flask import Blueprint, request, jsonify
from core.servicios.servicio_usuarios import servicio_usuarios
from src.core.validaciones.validador_usuario import validador_usuario
from src.core.validaciones.validador_rol import validador_rol
from src.core.validaciones.utils import * 
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import Conflict, BadRequest, NotFound, UnprocessableEntity

# TODO: generar docstrings
# TODO: preguntar por Forbidden y decorador de permisos
# TODO: preguntar si era necesaria la api de usuarios :')

logger = logging.getLogger(__name__)

bp = Blueprint("api_users", __name__, url_prefix="/api/users")
POR_PAGINA = 25

@bp.get("/")
def get_usuarios():
    page = request.args.get('page', 1, type=int)  
    sort_by = request.args.get('sort_by', 'apellido')
    order = request.args.get('order', 'asc')  
    filtros = request.args.get('filters',[])
    usuarios, total = servicio_usuarios.obtener_usuarios_paginados(filtros,sort_by,order,page,POR_PAGINA) 
    
    return jsonify({
        "total": total,
        "usuarios": usuarios
    }), 200

@bp.post("/")
def post_usuario():
    datos = request.get_json()
    validar_JSON(datos)
    validador_usuario.validar_campos(datos,True)
    validador_usuario.validar_mail_unico(datos['correo_electronico']) 
    # Si no hay rol, envia None
    validador_rol.validar_rol(datos.get('rol_id'))
    usuario = servicio_usuarios.crear_usuario(datos)
    logger.info("Usuario creado (id=%s)", usuario.id)
    return jsonify(mensaje="Usuario creado exitosamente."), 201

@bp.get("/<int:id_usuario>/")
def get_usuario(id_usuario):
    validador_usuario.validar_usuario(id_usuario)
    return jsonify(data=servicio_usuarios.obtener_usuario_id(id_usuario).to_dict()), 200
    

@bp.put("/<int:id_usuario>/")
def modificar_usuario(id_usuario):
    datos = request.get_json()
    validar_JSON(datos)
    incluir_contrasenia = 'contrasenia' in datos
    validador_usuario.validar_campos(datos,incluir_contrasenia)
    servicio_usuarios.actualizar_usuario(id_usuario, datos)
    logger.info("Usuario modificado (id=%s)", id_usuario)
    return jsonify(mensaje="Usuario actualizado exitosamente."), 200
    

@bp.delete("/<int:id_usuario>/")
def eliminar_usuario(id_usuario):
    validador_usuario.validar_id(id_usuario)
    validador_usuario.validar_no_admin(id_usuario)
    validador_usuario.validar_eliminar(id_usuario)
    servicio_usuarios.eliminar_usuario(id_usuario)
    logger.info("Usuario eliminado (id=%s)", id_usuario)
    return jsonify(mensaje="Usuario eliminado correctamente."), 200
            
@bp.patch("/<int:id_usuario>/")
def bloquear_usuario(id_usuario):
    validador_usuario.validar_id(id_usuario)
    validador_usuario.validar_no_admin(id_usuario)
    servicio_usuarios.bloquear_usuario(id_usuario)
    logger.info("Usuario bloqueado (id=%s)", id_usuario)
    return jsonify(mensaje="Usuario bloqueado exitosamente."), 200



# manejadores del blueprint -> atrapan las excepciones 
@bp.errorhandler(NotFound)
def no_encontrado(error):
    return jsonify(error= str(error)), 404

@bp.errorhandler(BadRequest)
def formato_erroneo(error):
    return jsonify(error=str(error)), 400

@bp.errorhandler(UnprocessableEntity)
def valor_incorrecto(error):
    return jsonify(error=str(error)), 422

@bp.errorhandler(Conflict)
def conflicto_bd(error):
    return jsonify(error=str(error)), 409

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    return jsonify(error=f"Error al conectarse con la base de datos: {str(error)}"), 500

@bp.errorhandler(Exception) 
def error_inesperado(error): 
    return jsonify(error=f"Error en el sistema: {str(error)}"), 500