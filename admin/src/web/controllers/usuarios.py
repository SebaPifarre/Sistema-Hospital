from flask import Blueprint, render_template, redirect, request, flash, session, url_for
from src.core.validaciones.validador_usuario import validar_campos, validar_act
from src.web.handlers.roles import requiere_permiso
from src.core.servicios.usuario_servicio import usuario_servicio
import logging

usuarios_bp=Blueprint("usuarios",__name__, url_prefix="/usuarios")
servicio = usuario_servicio()
logger = logging.getLogger(__name__)

@usuarios_bp.route("/", methods=['GET'])
@requiere_permiso('user_index')
def listar_usuarios():
    try:
        page = request.args.get('page', 1, type=int)  
        sort_by = request.args.get('sort_by', 'nombre')
        order = request.args.get('order', 'asc')   #parametros de la url
        paginacion = servicio.obtener_usuarios_paginados(page, sort_by, order)
        return render_template("usuarios/listar_usuarios.html", paginacion= paginacion, sort_by= sort_by, order= order)
    except Exception as e:
        flash(f"Error al obtener la lista de usuarios")
        return redirect(url_for('home'))

@usuarios_bp.route("/crear_usuario", methods=['POST', 'GET'])
@requiere_permiso('user_create')
def crear_usuario():
 try:
     if request.method == 'GET':
         return render_template("usuarios/crear.html")
     elif request.method == 'POST':
         datos = {
               'correo_electronico': request.form.get('correo_electronico'),
                'dni': request.form.get('dni'),
                'nombre': request.form.get('nombre'),
                'apellido': request.form.get('apellido'),
                'contrasenia': request.form.get('contrasenia'),
                'role_id': request.form.get('role_id', type=int),
                'sector_id': request.form.get('sector_id', type=int),
                'activo': request.form.get('activo') == "true" 
            }

         validar_campos(datos)   
         servicio.crear_usuario(datos)
         flash("Usuario creado exitosamente.", "success")
         logger.info("Usuario creado exitosamente por el usuario %s", session.get('user_id'))
         return redirect(url_for('usuarios.listar_usuarios'))
 except ValueError as e:
     flash(str(e))
     logger.error("Error de validación al crear usuario: %s", str(e))
     return render_template("usuarios/crear.html", datos_ingresados=datos)   
 except Exception as e:
     flash(str(e))
     logger.error("Error al crear usuario: %s", str(e))
     return redirect(url_for('usuarios.listar_usuarios'))



@usuarios_bp.route("actualizar/<int:usuario_id>", methods=['GET', 'POST'])
@requiere_permiso('user_update')
def actualizar_usuario(usuario_id):
    try:
        usuario = usuario_servicio.obtener_usuario_id(usuario_id)
        if request.method == 'GET':
         try:
            usuario=servicio.obtener_usuario_id(usuario_id)
            return render_template("usuarios/actualizar_usuario.html", usuario= usuario)
         except Exception as e:
             flash(str(e))
             return redirect(url_for('home'))
        elif request.method == 'POST':
         try:
             datos = {
                'correo_electronico': request.form.get('correo_electronico'),
                'dni': request.form.get('dni'),
                'nombre': request.form.get('nombre'),
                'apellido': request.form.get('apellido'),
                'contrasenia': request.form.get('contrasenia'),
                'role_id': request.form.get('role_id', type=int),
                'sector_id': request.form.get('sector_id', type=int),
                'activo': request.form.get('activo') == "true" 
             }
             if (not datos['contrasenia']):
                 validar_act(datos)
             else:
                 validar_campos(datos)
             servicio.actualizar_usuario(usuario_id, datos)
             logger.info("Usuario con id %s actualizado exitosamente por el usuario %s", usuario_id, session.get('user_id'))
             return redirect(url_for('usuarios.listar_usuarios'))
         except ValueError as e:
             flash(str(e))
             logger.error("Error de validación al actualizar usuario con id %s: %s", usuario_id, str(e))
             return render_template("usuarios/actualizar_usuario.html", usuario=usuario, datos_ingresados=datos)
         except Exception as e:
                logger.error("Error al actualizar usuario con id %s: %s", usuario_id, str(e))
                flash(str(e))
                return redirect(url_for('usuarios.actualizar_usuario',usuario_id=usuario_id))
    except Exception as e:
        flash(str(e))
        logger.error("Error al obtener usuario con id %s: %s", usuario_id, str(e))
        return redirect(url_for('home',))

@usuarios_bp.route("/bloquear/<int:usuario_id>", methods=['POST'])
@requiere_permiso('user_block')
def bloquear_usuario(usuario_id):
    try:
        if not usuario_id:
            flash("no se selecciono usuario a bloquear")
            return redirect(url_for('usuarios.listar_usuarios'))
        usuario_servicio.bloquear_usuario(usuario_id)
        flash("usuario bloqueado exitosamente")
        logger.info("Usuario con id %s bloqueado exitosamente por el usuario %s", usuario_id, session.get('user_id'))
        return redirect(url_for('usuarios.listar_usuarios'))
    except Exception as e:
        flash(str(e))
        logger.error("Error al bloquear usuario con id %s: %s", usuario_id, str(e))
        return redirect(url_for('usuarios.listar_usuarios'))

@usuarios_bp.route("detalle/<int:usuario_id>", methods=['GET'])
@requiere_permiso('user_show')
def detalle_usuario(usuario_id):
    try:
        usuario = usuario_servicio.obtener_usuario_id(usuario_id)
        return render_template("usuarios/detalle_usuario.html", usuario=usuario)
    except ValueError as e:
        flash(str(e))
        logger.error("Error de validación al obtener usuario con id %s: %s", usuario_id, str(e))
        return redirect(url_for('usuarios.listar_usuarios'))
    except Exception as e:
        flash(f"error en mostrar los detalles del usuario: {str(e)}")
        logger.error("Error al obtener detalles del usuario con id %s: %s", usuario_id, str(e))
        return redirect(url_for('usuarios.listar_usuarios'))

@usuarios_bp.route("/eliminar/<int:usuario_id>", methods=['DELETE'])
@requiere_permiso('user_destroy')
def eliminar_usuario(usuario_id):
    try:
        if not usuario_id:
             flash("no se selecciono usuario a eliminar")
             return redirect(url_for('usuarios.listar_usuarios'))
        usuario_servicio.eliminar_usuario(usuario_id)
        flash("")
        logger.info("Usuario con id %s eliminado exitosamente por el usuario %s", usuario_id, session.get('user_id'))
        return redirect(url_for("usuario.listar_usuarios"))
    except Exception as e:
     flash(f"error en el servidor : {str(e)}")
     logger.error("Error al eliminar usuario con id %s: %s", usuario_id, str(e))
     return redirect(url_for('usuario.listar_usuarios'))