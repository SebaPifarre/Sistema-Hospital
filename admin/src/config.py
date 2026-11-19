from datetime import timedelta
import os
from cachelib.file import FileSystemCache
from dotenv import load_dotenv

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'mysecretkey')
    TESTING = False
    SESSION_TYPE = 'cachelib'

    SESSION_PERMANENT = True

    PERMANENT_SESSION_LIFETIME = timedelta(hours=1)

    SESSION_COOKIE_HTTPONLY = True

    SESSION_COOKIE_SAMESITE = 'Lax'

    SESSION_CACHELIB = FileSystemCache(cache_dir='flask_session', threshold=500)

    SESSION_USE_SIGNER = True

    # cantidad máxima de personas en una misma entrega (configurable por variable de entorno)
    MAX_PERSONAS_POR_ENTREGA = int(os.environ.get('MAX_PERSONAS_POR_ENTREGA', 20))

    # --- JWT de la API (Flask-JWT-Extended) ---
    # clave que firma y verifica los JWT. Si no esta definida, la extension usa SECRET_KEY
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY')
    # el token viaja solo en la cookie HttpOnly: JavaScript no lo puede leer (mitiga XSS).
    # No se acepta el header Authorization: Bearer
    JWT_TOKEN_LOCATION = ['cookies']
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    # el Sector Comedor deja la tablet con la sesion abierta todo un turno (el kiosco no pide el login en
    # cada operacion), asi que su sesion dura mas.
    JWT_ACCESS_TOKEN_EXPIRES_COMEDOR = timedelta(hours=int(os.environ.get('SESION_COMEDOR_HORAS', 12)))
    JWT_ACCESS_COOKIE_PATH = '/api/'
    JWT_COOKIE_SAMESITE = 'Lax'
    # False: la cookie lleva fecha de expiracion (la misma que el token)
    JWT_SESSION_COOKIE = False
    # protección CSRF: POST/PUT/PATCH/DELETE exigen el header X-CSRF-TOKEN con el valor de la
    # cookie csrf_access_token. Es necesaria porque el navegador manda la cookie del token solo,
    # aunque el request lo arme otro sitio
    JWT_COOKIE_CSRF_PROTECT = True
    # True solo con HTTPS (ver ProductionConfig): con HTTP el navegador no guardaria la cookie
    JWT_COOKIE_SECURE = False

    # --- Login con Google (POST /api/auth/google) ---
    # Client ID del proyecto de Google Cloud Console. Identifica la app ante Google y NO es
    # secreto (tambien figura en el JavaScript del portal), por eso tiene un valor por defecto.
    # La variable de entorno permite usar otro sin tocar el codigo. Si queda vacio, el endpoint
    # responde 503. El client secret no se usa y nunca va en el repositorio
    GOOGLE_CLIENT_ID = os.environ.get(
        'GOOGLE_CLIENT_ID', '478437982974-0sgae3i1tk407jq9drlsuvaelffsm062.apps.googleusercontent.com'
    )

    # --- CORS de la API ---
    # Orígenes (esquema + dominio + puerto) desde los que el portal puede llamar a /api con las
    # cookies de la sesión. En producción el portal y la API están en dominios distintos:
    # el portal en grupo27.proyecto2026... y Flask en admin-grupo27.proyecto2026...
    # En desarrollo el proxy de Vite hace que sea el mismo origen, pero dejarlo no molesta.
    # La variable de entorno CORS_ORIGINS (separados por coma) permite cambiarlos sin tocar el código
    CORS_ORIGINS = [
        origen.strip() for origen in os.environ.get(
            'CORS_ORIGINS', 'https://grupo27.proyecto2026.linti.unlp.edu.ar,http://localhost:5173'
        ).split(',') if origen.strip()
    ]


class DevelopmentConfig(Config):
    load_dotenv()  
    TESTING = False
    DB_USER = os.environ.get('DB_USER', 'admin')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'admin')
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '5432')
    DB_NAME = os.environ.get('DB_NAME', 'ludovica')

    SQLALCHEMY_ENGINES = {
        'default': f'postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

    }

class ProductionConfig(Config):
    JWT_COOKIE_SECURE = True    # en produccion la cookie del JWT solo viaja por HTTPS

    SQLALCHEMY_ENGINES = {
        'default': os.environ.get('DATABASE_URL')
    }

class TestingConfig(Config):
    TESTING = True


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}