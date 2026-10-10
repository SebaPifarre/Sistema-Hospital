from functools import wraps
from flask import session, abort, flash, redirect, url_for
from src.core.servicios.usuario_servicio import usuario_servicio
from src.core.servicios.rol_service import rol_service

servicio = usuario_servicio()
def requiere_permiso(nombre_permiso):
   
    def decorador(f):
        @wraps(f)
        def funcion_decorada(*args, **kwargs):
            if 'user_id' not in session:
                flash("debes iniciar sesión para acceder a esta sección.")
                return redirect(url_for('auth.login(nombre del login)'))

            usuario_id = session['user_id']
            usuario = servicio.obtener_usuario_id(usuario_id)
            if not usuario or not usuario.activo:
                flash("usuario invalido o inexistente ")
                return redirect(url_for('auth.login'))
            if not rol_service.rol_tiene_permiso(usuario.role_id, nombre_permiso):
                 flash("no tienes permisos para realizar esta accion")
                 return redirect("layout.html")

            return f(*args, **kwargs)
            
        return funcion_decorada
    return decorador