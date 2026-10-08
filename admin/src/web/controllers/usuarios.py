from flask import Blueprint, render_template, redirect, request, flash, url_for
from src.core.modelos.usuario_related.usuarios import Usuario
from src.web.handlers.roles import requiere_permiso
from src.core.servicios import usuario_servicio

usuarios_bp=Blueprint("usuarios",__name__, url_prefix="/usuarios")

@usuarios_bp.route("/", methods=['GET'])
@requiere_permiso('user_index')
def listar_usuarios():
    try:
        page = request.args.get('page', 1, type=int)  
        sort_by = request.args.get('sort_by', 'nombre')
        order = request.args.get('order', 'asc')   #parametros de la url
        paginacion = usuario_servicio.obtener_usuarios_paginados(page, sort_by, order)
        return render_template("usuarios/listar_usuarios.html", paginacion= paginacion, sort_by= sort_by, order= order)
    except Exception as e:
        flash(f"Error al obtener la lista de usuarios")
        return redirect(url_for('home.index'))

@usuarios_bp.route("/crear", methods=['POST', 'GET'])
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

         errores = []
         if usuario_servicio.existe_mail(datos['correo_electronico']):
             errores.append("El correo electrónico ya se encuentra registrado.")

         if '@' not in datos['correo_electronico']:
             errores.append("Error: El correo debe contener al menos un '@'")
         if not datos['contrasenia'] or len(datos['contrasenia'])<8:
             errores.append("error: la contrasenia debe tener al menos 8 caracteres")
         if not datos['nombre'] or not datos['apellido'] or not datos['dni'] or not datos['role_id']:
             errores.append("error: todos los campos deben ser completados")

         if errores:
             for error in errores:
                  flash(error)
             return render_template("usuarios/crear.html", datos_ingresados=datos)      
         else:
             usuario_servicio.crear_usuario(datos)
             flash("Usuario creado exitosamente.", "success")
             return redirect(url_for('usuarios.listar_usuarios'))     
 except Exception as e:
     flash(str(e))
     return redirect(url_for('usuarios.listar_usuarios'))



@usuarios_bp.route("actualizar/<int:usuario_id>", methods=['GET', 'POST'])
@requiere_permiso('user_update')
def actualizar_usuario(usuario_id):
    try:
        usuario = usuario_servicio.obtener_usuario_id(usuario_id)
        if request.method == 'GET':
         try:
            return render_template("usuarios/actualizar_usuario.html", usuario= usuario)
         except Exception as e:
             flash(str(e))
             return redirect(url_for('home_index'))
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
             errores = []
             if '@' not in datos['correo_electronico']:
                 errores.append("Error: El correo debe contener al menos un '@'")
             if not datos['nombre'] or not datos['apellido'] or not datos['dni'] or not datos['role_id']:
                 errores.append("error: todos los campos deben ser completados")
             if not datos['contrasenia'] or len(datos['contrasenia'])<8:
                 errores.append("error: la contrasenia debe tener al menos 8 caracteres")
             if errores:
                 for error in errores:
                     flash(error)
                 return render_template("usuarios/actualizar_usuario.html", usuario=usuario, datos_ingresados=datos)
             else:
                 usuario_servicio.actualizar_usuario(usuario_id, datos)
                 return redirect(url_for('usuarios.listar_usuarios'))
         except Exception as e:
                flash(str(e))
                return redirect(url_for('usuarios.actualizar_usuario',usuario_id=usuario_id))
    except Exception as e:
        flash(str(e))
        return redirect(url_for('home.index',))

@usuarios_bp.route("/bloquear/<int:usuario_id>", methods=['POST'])
@requiere_permiso('user_destroy')
def bloquear_usuario(usuario_id):
    try:
        if not usuario_id:
            flash("no se selecciono usuario a bloquear")
            return redirect(url_for('usuarios.listar_usuarios'))
        usuario_servicio.bloquear_usuario(usuario_id)
        flash("usuario bloqueado exitosamente")
        return redirect(url_for('usuarios.listar_usuarios'))
    except Exception as e:
        flash(str(e))
        return redirect(url_for('usuarios.listar_usuarios'))

@usuarios_bp.route("detalle/<int:usuario_id>", methods=['GET'])
@requiere_permiso('user_show')
def detalle_usuario(usuario_id):
    try:
        usuario = usuario_servicio.obtener_usuario_id(usuario_id)
        return render_template("usuarios/detalle_usuario.html", usuario=usuario)
    except ValueError as e:
        flash(str(e))
        return redirect(url_for('usuarios.listar_usuarios'))
    except Exception as e:
        flash(f"error en mostrar los detalles del usuario: {str(e)}")
        return redirect(url_for('usuarios.listar_usuarios'))