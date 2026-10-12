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
    activo: Mapped[bool] = mapped_column(default=True)  # Para borrado lógico
    __abstract__ = True

TIPOS_PERSONAL = ("Residente", "Personal Fijo")

def seed_tipos_personal():
    # Carga los tipos de personal predefinidos. Si ya existen no los toca, asi que se puede llamar en cada arranque.
    
    from src.core.modelos import TipoPersonalHospital
    for nombre in TIPOS_PERSONAL:
        existente = db.session.scalar(select(TipoPersonalHospital).where(TipoPersonalHospital.nombre == nombre))
        if existente is None:
            db.session.add(TipoPersonalHospital(nombre=nombre))
    db.session.commit()

MENUS = ("General", "Vegetariano", "Celíaco")

def seed_menus():
    # Igual que los tipos de personal: carga los tipos de menu que falten y deja los que ya estan.
    from src.core.modelos import Menu
    for nombre in MENUS:
        existente = db.session.scalar(select(Menu).where(Menu.name == nombre))
        if existente is None:
            db.session.add(Menu(name=nombre))
    db.session.commit()

TIPOS_DE_COMIDA = ("Desayuno", "Almuerzo", "Merienda", "Cena")

def seed_tipos_de_comida():
    # Igual que los menus: carga los tipos de comida que falten y deja los que ya estan.
    from src.core.modelos import TipoDeComida
    for tipo in TIPOS_DE_COMIDA:
        existente = db.session.scalar(select(TipoDeComida).where(TipoDeComida.tipo == tipo))
        if existente is None:
            db.session.add(TipoDeComida(tipo=tipo))
    db.session.commit()

def reset_db():
    import src.core.modelos

    BaseModel.metadata.drop_all(db.engine)
    BaseModel.metadata.create_all(db.engine)
    seed_tipos_personal()
    seed_menus()
    seed_tipos_de_comida()

def init_db():
    import src.core.modelos  # Esto lo pongo para probar que el deploy cree las tablas
    BaseModel.metadata.create_all(db.engine)
    seed_tipos_personal()
    seed_menus()
    seed_tipos_de_comida()