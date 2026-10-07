from flask import Blueprint, abort, flash,request, redirect, render_template, session, url_for
from functools import wraps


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

    # lo dejo comentado hasta que se implementen las funciones de usuario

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


    # tengo que agregar los permisos a la sesion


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