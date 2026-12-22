from flask import Blueprint, abort, flash,request, redirect, render_template, session, url_for
from functools import wraps
from src.core.servicios.servicio_roles import servicio_roles
from src.core.servicios.servicio_usuarios import servicio_usuarios
from src.core.database import db
from src.core.modelos import Usuario
from werkzeug.exceptions import HTTPException
from src.core.validaciones.validador_login import validar_credenciales, usuario_habilitado
import logging

"""
Autenticación de la app privada usando la sesión de Flask (cookie firmada).
Solo los administradores pueden usar la app privada.
Define el login y logout junto con los decoradores de login_requerido y requiere_permiso.
"""


auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
logger = logging.getLogger(__name__)

ROL_ADMIN = "Admin"    # la aplicacion web es solo para administradores (los demas roles usan la API)


def es_admin(usuario):
    return usuario.tipo_usuario.rol == ROL_ADMIN


def login_requerido(f):
    """
    Decorador que verifica si el usuario ha iniciado sesión y es un administrador activo.
    Si no ha iniciado sesión, redirige al login.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        
        if 'user_id' not in session:
            flash('Debe iniciar sesión para acceder a esta página.', 'error')
            return redirect(url_for('auth.login'))
        
        #obtiene el usuario con el id de la sesión.
        usuario = servicio_usuarios.obtener_usuario_id(session['user_id'])

        # si no es admin o esta dado de baja borra la sesión y redirige.
        if not usuario or not usuario_habilitado(usuario) or not es_admin(usuario):
            logger.warning("Acceso rechazado: el usuario %s no es un administrador activo (%s %s)", session['user_id'], request.method, request.path)
            session.clear()
            flash('Solo los administradores pueden acceder a esta sección.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def requiere_permiso(*nombres_permisos):
    """
    Decorador que verifica si el usuario tiene los permisos necesarios
    que llegan por parámetro.
    Dentro también verifica si está loggeado.
    """
    # el usuario tiene que cumplir con TODOS los permisos recibidos
    if not nombres_permisos:
        raise ValueError("requiere_permiso necesita al menos un permiso")

    def decorador(f):
        @wraps(f)
        def funcion_decorada(*args, **kwargs):
            if 'user_id' not in session:
                flash("Debe iniciar sesión para acceder a esta página.", "error")
                return redirect(url_for('auth.login'))
            
            usuario_id = session['user_id']
            usuario = servicio_usuarios.obtener_usuario_id(usuario_id)
            
            if not usuario or not usuario_habilitado(usuario):
                logger.warning("Acceso rechazado: la sesion tiene un usuario invalido (id=%s) (%s %s)", usuario_id, request.method, request.path)
                flash("Usuario inválido o inexistente.", "error")
                return redirect(url_for('auth.login'))
            if not es_admin(usuario):    # los demas roles tienen permisos pero usan la API, no la aplicacion web
                logger.warning("Acceso rechazado: el usuario %s no es administrador (%s %s)", usuario.id, request.method, request.path)
                session.clear()
                flash("Solo los administradores pueden acceder a esta sección.", "error")
                return redirect(url_for('auth.login'))

            # verifica que el usuario tenga todos los permisos requeridos
            # abort activa el errorhandler 403 de la app
            if not servicio_roles.rol_tiene_permisos(usuario.rol_id, nombres_permisos):
                abort(403) 

            return f(*args, **kwargs)
            
        return funcion_decorada
    return decorador


@auth_bp.get('/login/')
def login():
    """Muestra el formulario de login. Si ya hay una sesión iniciada, redirige al home."""
    if 'user_id' in session:
        return redirect(url_for('home'))
    return render_template('auth/login.html')

@auth_bp.get('/perfil/')
@login_requerido
def perfil():
    """Muestra los datos del administrador logueado."""
    usuario = servicio_usuarios.obtener_usuario_id(session['user_id'])
    return render_template('auth/perfil.html', usuario=usuario)


@auth_bp.post('/authenticate')
def authenticate():
    """
    Autentica al usuario.
    Valida las credenciales y establece la sesión si son correctas.
    """
    try:
        user = validar_credenciales(request.form.get('email'), request.form.get('password'))
    except HTTPException as e:    # faltan datos o las credenciales no sirven
        flash(e.description, 'error')
        return redirect(url_for('auth.login'))

    if not es_admin(user):
        logger.warning("Login web rechazado: el usuario %s no es administrador", user.id)
        flash('Solo los administradores pueden iniciar sesión en esta aplicación.', 'error')
        return redirect(url_for('auth.login'))

    session.clear()
    session.permanent = True    # se renueva con cada request y vence a la hora sin uso
    session['user_id'] = user.id
    session['nombre'] = user.nombre
    session['apellido'] = user.apellido
    logger.info("Login web exitoso (usuario=%s)", user.id)




    flash('Bienvenido, {}!'.format(user.nombre), 'success')
    return redirect(url_for('home'))

@auth_bp.post('/logout')
@login_requerido
def logout():
    """Cierra la sesión del usuario."""
    logger.info("Sesion cerrada (usuario=%s)", session.get('user_id'))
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
