from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String, select
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase
from sqlalchemy.exc import SQLAlchemyError

db = SQLAlchemy() # Base de datos instanciada

def init_app(app): # Esto se llama desde la app factory
    db.init_app(app)
    return db

def commit():
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

class BaseModel(DeclarativeBase):  # Cualquier característica común va acá.
    """Base model class for all models."""
   
    id: Mapped[int] = mapped_column(primary_key=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=func.now(), onupdate=func.now()
    )
    activo: Mapped[bool] = mapped_column(default=True) 
    __abstract__ = True

    borrado_logico: Mapped[bool] = mapped_column(default=False)  # Campo para borrado lógico

def reset_db():
    import src.core.modelos
    from src.core.seed import seed_tipos_personal, seed_menus, seed_tipos_de_comida
    BaseModel.metadata.drop_all(db.engine)
    BaseModel.metadata.create_all(db.engine)
    seed_tipos_personal()
    seed_menus()
    seed_tipos_de_comida()

def init_db():
    import src.core.modelos  # Esto lo pongo para probar que el deploy cree las tablas
    from src.core.seed import seed_tipos_personal, seed_menus, seed_tipos_de_comida
    BaseModel.metadata.create_all(db.engine)
    seed_tipos_personal()
    seed_menus()
    seed_tipos_de_comida()