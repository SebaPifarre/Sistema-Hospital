from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

db = SQLAlchemy() # Base de datos instanciada

def init_app(app): # Esto se llama desde la app factory
    db.init_app(app)
    return db

class BaseModel(DeclarativeBase): 
    """Base model class for all models."""
    # Poner id, fecha creación, fecha últ modificación.
    __abstract__ = True

def reset_db():
    pass