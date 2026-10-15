from flask import Blueprint, abort, flash,request, redirect, render_template, session, url_for
from functools import wraps
from src.core.servicios.servicio_roles import servicio_roles
from src.core.database import db
from src.core.modelos import Usuario
from werkzeug.exceptions import HTTPException
from src.core.validaciones.validador_login import validar_credenciales, usuario_habilitado
import logging

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
logger = logging.getLogger(__name__)

def login_requerido(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Debe iniciar sesión para acceder a esta página.', 'error')
            logger.warning("Intento de acceso sin sesión iniciada.")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def obtener_usuario_id(usuario_id):
    # PLACEHOLDER: reemplazar por el servicio de usuarios cuando este implementado
    return db.session.get(Usuario, usuario_id)


def requiere_permiso(*nombres_permisos):
    # el usuario tiene que cumplir con TODOS los permisos recibidos
    if not nombres_permisos:
        raise ValueError("requiere_permiso necesita al menos un permiso")

    def decorador(f):
        @wraps(f)
        def funcion_decorada(*args, **kwargs):
            if 'user_id' not in session:
                flash("debes iniciar sesión para acceder a esta sección.")
                logger.warning("Intento de acceso sin sesión iniciada.")
                return redirect(url_for('auth.login'))
            #seba aca saca estas lineas de codigo y agarra el rol directamente de la sesion (no se como le pusiste al rol)
            usuario_id = session['user_id']
            usuario = obtener_usuario_id(usuario_id)
            if not usuario or not usuario_habilitado(usuario):
                flash("usuario invalido o inexistente ")
                return redirect(url_for('auth.login'))
            if not servicio_roles.rol_tiene_permisos(usuario.rol_id, nombres_permisos):
                abort(403) 

            return f(*args, **kwargs)
            
        return funcion_decorada
    return decorador


@auth_bp.get('/login/')
def login():
    return render_template('auth/login.html')

@auth_bp.post('/authenticate')
def authenticate():
    try:
        user = validar_credenciales(request.form.get('email'), request.form.get('password'))
    except HTTPException as e:    # faltan datos o las credenciales no sirven
        flash(e.description, 'error')
        return redirect(url_for('auth.login'))

    session.clear()
    session['user_id'] = user.id
    session['nombre'] = user.nombre
    session['apellido'] = user.apellido




    flash('Bienvenido, {}!'.format(user.nombre), 'success')
    return redirect(url_for('home'))

@auth_bp.post('/logout')
@login_requerido
def logout():
    session.clear()
    flash('Sesión cerrada correctamente.', 'success')
    return redirect(url_for('auth.login'))

# def permiso_requerido(permiso):
#     def decorator(f):
#         @wraps(f)
#         def wrapper(*args, **kargs):
#             if 'user_id' not in session:
#                 flash('Debe iniciar sesión para acceder a esta página.', 'error')
#                 return redirect(url_for('auth.login'))
#             if permiso not in session.get('user_permissions', []):
#                 abort(403)
#             return f(*args, **kargs)
#         return wrapper
#     return decorator
