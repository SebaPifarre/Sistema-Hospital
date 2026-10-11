from flask import Blueprint, abort, flash,request, redirect, render_template, session, url_for
from functools import wraps
# from sqlalchemy import select
# import bcrypt
# from src.core.database import db
# from src.core.modelos import Usuario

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

    # lo dejo comentado hasta que se pushee el resto

    # user = check_user(email, passw)

    # if user is None:
    #     flash('Datos incorrectos.', 'error')
    #     return redirect(url_for('auth.login'))

    # if not user.activo:
    #     flash('Usuario inactivo.', 'error')
    #     return redirect(url_for('auth.login'))

    # session.clear()
    # session['user_id'] = user.id
    # session['user_email'] = user.correo_electronico


    # tengo que agregar los permisos a la sesion(al final no)


    # flash('Bienvenido, {}!'.format(user.nombre), 'success')
    # return redirect(url_for('home'))

    # Agrego esto para que no crashee por ahora
    return redirect(url_for('auth.login'))

@auth_bp.get('/logout')
def logout():
    if 'user_id' in session:
        session.clear()
        flash('Sesión cerrada correctamente.', 'success')
    else:
        flash('No hay sesión activa.', 'error')
    return redirect(url_for('auth.login'))

# lo dejo comentado hasta que llegue la parte de usuarios (feature/users). Para activarlo:

# # hash de relleno: si el email no existe se verifica igual contra este, asi tarda lo mismo y no se puede saber que emails estan registrados
# HASH_RELLENO = bcrypt.hashpw(b"relleno", bcrypt.gensalt()).decode()
#
# def check_user(email, password):
#     # devuelve el usuario si el email existe y la contraseña coincide, sino None
#     user = db.session.scalar(select(Usuario).where(Usuario.correo_electronico == email))
#     hash_guardado = user.contrasenia if user else HASH_RELLENO
#     try:
#         coincide = bcrypt.checkpw(password.encode(), hash_guardado.encode())
#     except ValueError:    # el hash guardado no es un bcrypt valido, o la contraseña supera los 72 bytes
#         return None
#     return user if (user and coincide) else None

def login_requerido(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Debe iniciar sesión para acceder a esta página.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def permiso_requerido(permiso):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kargs):
            if 'user_id' not in session:
                flash('Debe iniciar sesión para acceder a esta página.', 'error')
                return redirect(url_for('auth.login'))
            if permiso not in session.get('user_permissions', []):
                flash('No tiene permiso para acceder a esta página.', 'error')
                abort(403)
            return f(*args, **kargs)
        return wrapper
    return decorator