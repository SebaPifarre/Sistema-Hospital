'''from functools import wraps
from flask import session, abort, flash, redirect, url_for
from src.core.servicios.servicio_usuarios import servicio_usuarios as servicio
from src.core.servicios.servicio_roles import servicio_roles

def requiere_permiso(nombre_permiso):
   
    def decorador(f):
        @wraps(f)
        def funcion_decorada(*args, **kwargs):
            if 'user_id' not in session:
                flash("debes iniciar sesión para acceder a esta sección.", "error")
                return redirect(url_for('auth.login'))
            #seba aca saca estas lineas de codigo y agarra el rol directamente de la sesion (no se como le pusiste al rol)
            usuario_id = session['user_id']
            usuario = servicio.obtener_usuario_id(usuario_id)
            if not usuario or not usuario.activo:
                flash("usuario invalido o inexistente ", "error")
                return redirect(url_for('auth.login'))
            if not servicio_roles.rol_tiene_permiso(usuario.role_id, nombre_permiso):
                 flash("no tienes permisos para realizar esta accion","error")
                 return redirect("home")
              
            return f(*args, **kwargs)
            
        return funcion_decorada
    return decorador'''
