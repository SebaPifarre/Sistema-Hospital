from flask import Flask
from flask import render_template
from web.handlers import error
from flask import Flask, abort

def create_app(static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)

    @app.route('/')
    def home():
        return render_template('home.html')

    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_server_error)

#para probar errores 401 y 500
    @app.route('/error-401')
    def error_401():
        abort(401)

    @app.route('/error-500')
    def error_500():
        abort(500)

    return app