from flask import Blueprint, abort, flash,request, redirect, render_template, session, url_for
from functools import wraps
from src.core.servicios.rol_service import rol_service
from src.core.database import db
from src.core.modelos import Usuario
from sqlalchemy import select
import bcrypt

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.get('/login/')
def login():
    return render_template('auth/login.html')

@auth_bp.post('/authenticate')
def authenticate():
    email = request.form.get('email')
    passw = request.form.get('password')

    if not email or not passw:
        flash('Complete el email y contraseña.', 'error')
        return redirect(url_for('auth.login'))


    user = check_user(email, passw)

    if user is None:
        flash('Datos incorrectos.', 'error')
        return redirect(url_for('auth.login'))

    if user.borrado_logico:
        flash('Usuario inactivo.', 'error')
        return redirect(url_for('auth.login'))

    session.clear()
    session['user_id'] = user.id
    session['user_email'] = user.correo_electronico




    flash('Bienvenido, {}!'.format(user.nombre), 'success')
    return redirect(url_for('home'))

@auth_bp.get('/logout')
def logout():
    if 'user_id' in session:
        session.clear()
        flash('Sesión cerrada correctamente.', 'success')
    else:
        flash('No hay sesión activa.', 'error')
    return redirect(url_for('auth.login'))

# hash de relleno: si el email no existe se verifica igual contra este, asi tarda lo mismo y no se puede saber que emails estan registrados
HASH_RELLENO = bcrypt.hashpw(b"relleno", bcrypt.gensalt()).decode()

def check_user(email, password):
    # devuelve el usuario si el email existe y la contraseña coincide, sino None
    user = db.session.scalar(select(Usuario).where(Usuario.correo_electronico == email))
    hash_guardado = user.contrasenia if user else HASH_RELLENO
    try:
        coincide = bcrypt.checkpw(password.encode(), hash_guardado.encode())
    except ValueError:    # el hash guardado no es un bcrypt valido, o la contraseña supera los 72 bytes
        return None
    return user if (user and coincide) else None

def login_requerido(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Debe iniciar sesión para acceder a esta página.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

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
                return redirect(url_for('auth.login'))
            #seba aca saca estas lineas de codigo y agarra el rol directamente de la sesion (no se como le pusiste al rol)
            usuario_id = session['user_id']
            usuario = obtener_usuario_id(usuario_id)
            if not usuario or usuario.borrado_logico:
                flash("usuario invalido o inexistente ")
                return redirect(url_for('auth.login'))
            if not rol_service.rol_tiene_permisos(usuario.rol_id, nombres_permisos):
                abort(403) 

            return f(*args, **kwargs)
            
        return funcion_decorada
    return decorador
