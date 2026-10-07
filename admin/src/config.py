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