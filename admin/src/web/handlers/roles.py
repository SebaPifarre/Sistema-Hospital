from functools import wraps
from flask import session, abort, flash, redirect, url_for
from src.core.servicios import usuario_servicio


def requiere_permiso(nombre_permiso):
   
    def decorador(f):
        @wraps(f)
        def funcion_decorada(*args, **kwargs):
            if 'user_id' not in session:
                flash("Debes iniciar sesión para acceder a esta sección.")
                return redirect(url_for('auth.login'))

            usuario_id = session['user_id']
            usuario = usuario_servicio.obtener_usuario_id(usuario_id)
            if not usuario or not usuario.activo:
                abort(403, description="tu cuenta no es valida en el sistema")
            tiene_permiso = False
            
            if usuario.role and usuario.role.permissions:
                for permiso in usuario.role.permissions:
                    if permiso.rol == nombre_permiso:
                        tiene_permiso = True
                        break
            if not tiene_permiso:
                abort(403, description="No tienes los permisos necesarios para realizar esta acción.")

            return f(*args, **kwargs)
            
        return funcion_decorada
    return decorador