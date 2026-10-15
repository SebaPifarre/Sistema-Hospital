from flask import Blueprint, abort, flash,request, redirect, render_template, session, url_for
from functools import wraps
from src.core.servicios.servicio_roles import servicio_roles
from src.core.servicios.servicio_sectores import ServicioSector as servicio_sector
from src.core.database import db
from src.core.modelos import Usuario
from sqlalchemy import select
import bcrypt

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

ROL_ADMIN = "Admin"    # la aplicacion web es solo para administradores (los demas roles usan la API)


def es_admin(usuario):
    return usuario.tipo_usuario.rol == ROL_ADMIN


def login_requerido(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Debe iniciar sesión para acceder a esta página.', 'error')
            return redirect(url_for('auth.login'))
        usuario = obtener_usuario_id(session['user_id'])
        if not usuario or usuario.borrado_logico or not es_admin(usuario):
            session.clear()
            flash('Solo los administradores pueden acceder a esta sección.', 'error')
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
                flash("Debe iniciar sesión para acceder a esta página.", "error")
                return redirect(url_for('auth.login'))
            #seba aca saca estas lineas de codigo y agarra el rol directamente de la sesion (no se como le pusiste al rol)
            usuario_id = session['user_id']
            usuario = obtener_usuario_id(usuario_id)
            if not usuario or usuario.borrado_logico:
                flash("Usuario inválido o inexistente.", "error")
                return redirect(url_for('auth.login'))
            if not es_admin(usuario):    # los demas roles tienen permisos pero usan la API, no la aplicacion web
                session.clear()
                flash("Solo los administradores pueden acceder a esta sección.", "error")
                return redirect(url_for('auth.login'))
            if not servicio_roles.rol_tiene_permisos(usuario.rol_id, nombres_permisos):
                abort(403) 

            return f(*args, **kwargs)
            
        return funcion_decorada
    return decorador


@auth_bp.get('/login/')
def login():
    return render_template('auth/login.html')

@auth_bp.get('/perfil/')
@login_requerido
def perfil():
    id_usuario = session['user_id']
    usuario = obtener_usuario_id(id_usuario)
    if (usuario.sector_id):
        sector = servicio_sector.get_sector_by_id(usuario.sector_id)
    else:
        sector = None
    return render_template('auth/perfil.html', usuario=usuario, sector=sector)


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

    if not es_admin(user):
        flash('Solo los administradores pueden iniciar sesión en esta aplicación.', 'error')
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
