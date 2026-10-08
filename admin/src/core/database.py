from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

db = SQLAlchemy() # Base de datos instanciada

def init_app(app): # Esto se llama desde la app factory
    db.init_app(app)
    return db

class ValidacionException(Exception):
    def __init__(self, errores):
        super().__init__("Datos invalidos")
        self.errores = errores  

class BaseModel(DeclarativeBase):  # Cualquier característica común va acá.
    """Base model class for all models."""
   
    id: Mapped[int] = mapped_column(primary_key=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=func.now(), onupdate=func.now()
    )
    activo: Mapped[bool] = mapped_column(default=True)  # Para borrado lógico
    __abstract__ = True

def reset_db():
    import src.core.modelos

    BaseModel.metadata.drop_all(db.engine)
    BaseModel.metadata.create_all(db.engine)

def init_db():
    import src.core.modelos  # Esto lo pongo para probar que el deploy cree las tablas
    BaseModel.metadata.create_all(db.engine)