from flask import Blueprint, flash,request, redirect, render_template, session, url_for


auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.get('/login')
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
    # flash('Bienvenido, {}!'.format(user.nombre), 'success')
    # return redirect(url_for('home'))

@auth_bp.get('/logout')
def logout():
    if 'user_id' in session:
        session.clear()
        flash('Sesión cerrada correctamente.', 'success')
    else:
        flash('No hay sesión activa.', 'error')
    return redirect(url_for('auth.login'))