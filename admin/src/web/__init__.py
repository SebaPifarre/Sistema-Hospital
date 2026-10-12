from flask import Flask, flash, session
from flask import render_template
from src.web.handlers import error
from src.core import database
from src.config import config
from src.config import config
from src.web.api.init import bp as api_bp
from src.web.controllers.sectores import bp as sectores_bp
from src.web.controllers.personal import bp as personal_bp
from src.web.controllers.menus import bp as menus_bp

def create_app(env='development', static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)

    app.config.from_object(config[env])

    database.init_app(app)

    with app.app_context():   # Esto es para probar el deploy
        database.init_db()

    @app.route('/')
    def home():
        session["nombre"] = "Sesión de"
        session["apellido"] = "Prueba" 
        flash("Mensaje de prueba", "success")
        return render_template("home.html")

    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_server_error)

    app.register_blueprint(api_bp)
    app.register_blueprint(sectores_bp)
    app.register_blueprint(personal_bp)
    app.register_blueprint(menus_bp)
    
    @app.cli.command('reset-db')
    def reset_db():
        database.reset_db()
        print("Database reset completed.")

    return app