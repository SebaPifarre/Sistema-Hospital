from flask import Flask, flash, session, request
from flask import render_template
from flask_session import Session
from flask_cors import CORS
from src.web.handlers import error
from src.core import database
from src.web.controllers.usuarios import bp as usuarios_bp
from src.core.database import db, reset_db
from sqlalchemy.exc import ProgrammingError
from src.web.controllers.auth import auth_bp, login_requerido, es_admin
from src.config import config
from src.core.logs import configurar_logs
import logging

logger = logging.getLogger(__name__)

server_session = Session()
from src.config import config
from src.web.api.init import api_bp
from src.web.api.auth import jwt
from src.web.controllers.sectores import bp as sectores_bp
from src.web.controllers.personal import bp as personal_bp
from src.web.controllers.menus import bp as menus_bp
from src.web.controllers.configuraciones import bp as config_bp
from src.core.servicios.service_configuraciones import ConfiguracionesService
from src.core.servicios.servicio_usuarios import servicio_usuarios

def create_app(env='development', static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)

    app.config.from_object(config[env])

    configurar_logs()

    database.init_app(app)
    server_session.init_app(app)
    jwt.init_app(app)   # JWT de la API
    # el portal (otro dominio en producción) puede llamar a /api mandando las cookies de la sesión.
    # Solo los orígenes de CORS_ORIGINS; el panel de administración no se expone
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
        allow_headers=["Content-Type", "X-CSRF-TOKEN", "X-Pedido-Permiso"],
    )

    with app.app_context():   # Esto es para probar el deploy
        try:
            database.init_db()
            logger.info("Base de datos lista (esquema y datos iniciales verificados)")
        except ProgrammingError:   # esquema de la bd desactualizado: se deja arrancar para poder correr 'flask reset-db'
            db.session.rollback()
            database.reset_db()
            # Cuando pusheemos a producción vamos a tener problemas con que la db remota no respeta
            # el modelo actual, vamos a tener que hacer reset-db acá para actualizar el esquema
            logger.warning("El esquema de la base de datos esta desactualizado, corre 'flask reset-db'")

    @app.route('/')
    @login_requerido
    def home():
        return render_template('home.html')

    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(403, error.forbidden)
    app.register_error_handler(500, error.internal_server_error)

    app.url_map.strict_slashes = False
    
    app.register_blueprint(api_bp)
    app.register_blueprint(auth_bp)

    app.register_blueprint(sectores_bp)
    app.register_blueprint(personal_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(menus_bp)
    app.register_blueprint(config_bp)

    
    @app.cli.command('reset-db')
    def reset_db():
        database.reset_db()
        print("Database reset completed.")



    @app.before_request
    def verificar_mantenimiento():
         #Dejar pasar los archivos estáticos (CSS, JS, imágenes) 
        if request.endpoint and 'static' in request.endpoint:
            return None
        # La API responde con JSON desde controlar_mantenimiento(); no devolver HTML aquÃ­.
        if request.path.startswith("/api/"):
            return None
        servicio = ConfiguracionesService()
        config = servicio.obtener_config()
        
        if config.mantenimiento_activo:
           if request.endpoint in ['auth.login', 'auth.authenticate']:   # authenticate tambien, si no el admin no puede iniciar sesion
             return None    
       #Permitir navegar a los administradores logueados para que puedan apagar el mantenimiento
           usuario_id = session.get('user_id')
           usuario = servicio_usuarios.obtener_usuario_id(usuario_id) if usuario_id else None
           if usuario and not usuario.borrado_logico and es_admin(usuario):
             return None 
           return render_template("mantenimiento.html", mensaje=config.mensaje_mantenimiento), 503

    logger.info("Aplicacion iniciada (entorno=%s)", env)

    from flask import request, jsonify

    @app.before_request
    def controlar_mantenimiento():

       if not request.path.startswith("/api/"):
          return None

       if request.path == "/api/configuracion/" and request.method == "GET":
          return None

       if request.method == "OPTIONS":
          return None
       servicio= ConfiguracionesService()
       configuracion = servicio.obtener_config()

       if configuracion.mantenimiento_activo:
          return jsonify({
             "error": "maintenance_mode",
             "mensaje": configuracion.mensaje_mantenimiento
          }), 503

       return None
    return app
