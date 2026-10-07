from flask import Flask
from flask import render_template
from flask_session import Session
from src.web.handlers import error
from src.core import database
from src.web.controllers.auth import auth_bp

from src.config import config

server_session = Session()

def create_app(env='development', static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)

    app.config.from_object(config[env])

    database.init_app(app)
    server_session.init_app(app)

    with app.app_context():   # Esto es para probar el deplyo 
        database.init_db()

    @app.route('/')
    def home():
        return render_template('home.html')


    app.register_blueprint(auth_bp)
    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_server_error)

    @app.cli.command('reset-db')
    def reset_db():
        database.reset_db()
        print("Database reset completed.")

    return app