from flask import Blueprint, render_template, redirect, request, flash, url_for
from src.core.validaciones.validador_usuario import validador_usuario
from src.core.servicios.servicio_usuarios import servicio_usuarios
from werkzeug.exceptions import HTTPException, NotFound

bp=Blueprint("usuarios",__name__,url_prefix="/usuarios")

@bp.get("/")
# @requiere_permiso('user_index')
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

@bp.get("/<int:id_usuario>/")
# @requiere_permiso('user_show')
def get_usuario(id_usuario):
    validador_usuario.validar_usuario(id_usuario)
    usuario = servicio_usuarios.obtener_usuario_id(id_usuario).to_dict()
    return render_template("usuarios/detalle_usuario.html", usuario=usuario)
        
@bp.post("/")
def post_usuario():
    # trae los datos de la peticion en forma de diccionario
    datos = request.form()
    validar_JSON(datos)
    validador_usuario.validar_campos(datos)
    validador_usuario.validar_mail_unico(datos['correo_electronico']) 
    # Si no hay rol, envia None
    validador_rol.validar_rol(datos.get('rol_id'))
    servicio_usuarios.crear_usuario(datos)
    flash("Usuario creado exitosamente.", "success")
    return redirect(url_for('usuarios.listar_usuarios'))

@bp.put("/<int:id_usuario>/")
# @requiere_permiso('user_update')
def modificar_usuario(id_usuario):
    datos = request.get_json()
    validar_JSON(datos)
    incluir_contrasenia = 'contrasenia' in datos
    validador_usuario.validar_campos(datos,incluir_contrasenia)
    servicio_usuarios.actualizar_usuario(id_usuario, datos)
    return redirect(url_for('usuarios.listar_usuarios'))

@bp.delete("/<int:id_usuario>/")
# @requiere_permiso('user_destroy')
def eliminar_usuario(id_usuario):
    if id_usuario is None:
        flash("no se selecciono usuario a eliminar")
        return redirect(url_for('usuarios.listar_usuarios'))        
    validador_usuario.validar_id(id_usuario)
    validador_usuario.validar_no_admin(id_usuario)
    validador_usuario.validar_eliminar(id_usuario)
    servicio_usuarios.eliminar_usuario(id_usuario)
    flash("usuario eliminado exitosamente")
    return redirect(url_for('usuarios.listar_usuarios'))

@bp.patch("/<int:id_usuario>/")
def bloquear_usuario(id_usuario):
    validador_usuario.validar_id(id_usuario)
    validador_usuario.validar_no_admin(id_usuario)
    servicio_usuarios.bloquear_usuario(id_usuario)
    flash("usuario bloqueado exitosamente")
    return redirect(url_for('usuarios.listar_usuarios'))

@bp.errorhandler(HTTPException)
def error_http(error):
    flash(error.description, "error")
    return redirect(url_for("usuarios.listar_usuarios"))
