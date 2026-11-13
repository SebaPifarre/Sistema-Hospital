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

    # --- JWT de la API (Flask-JWT-Extended) ---
    # clave que firma y verifica los JWT. Si no esta definida, la extension usa SECRET_KEY
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY')
    # donde se busca el token: la cookie (portal Vue) o el header Authorization: Bearer (curl, Postman)
    # tengo que preguntar a josué si dejamos las dos o no
    JWT_TOKEN_LOCATION = ['headers', 'cookies']
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_ACCESS_COOKIE_PATH = '/api/'
    JWT_COOKIE_SAMESITE = 'Lax'
    # False: la cookie lleva fecha de expiracion (la misma que el token)
    JWT_SESSION_COOKIE = False
    # cuando el token viene por cookie, POST/PUT/PATCH/DELETE exigen el header X-CSRF-TOKEN
    JWT_COOKIE_CSRF_PROTECT = True
    # True solo con HTTPS (ver ProductionConfig): con HTTP el navegador no guardaria la cookie
    JWT_COOKIE_SECURE = False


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