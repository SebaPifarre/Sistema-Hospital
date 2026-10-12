from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String, select
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

db = SQLAlchemy() # Base de datos instanciada

def init_app(app): # Esto se llama desde la app factory
    db.init_app(app)
    return db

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

def seed_Configuracion():
    from src.core.modelos.configuracion.mantenimiento import Mantenimiento
    from src.core.modelos.configuracion.paginacion import Paginacion
    existe= db.session.scalar(select(Mantenimiento).where(Mantenimiento.id==1))
    if not existe:
        nuevo_mantenimiento = Mantenimiento(
            mantenimiento_activo=False, 
            mensaje_mantenimiento="El sitio está en mantenimiento."
        )
        db.session.add(nuevo_mantenimiento)
    else:
        existe.mantenimiento_activo = False
    existe= db.session.scalar(select(Paginacion).where(Paginacion.id==1))
    if not existe: 
        nueva_paginacion = Paginacion(elementos_por_pagina=25)
        db.session.add(nueva_paginacion)
    db.session.commit()

def reset_db():
    import src.core.modelos

    BaseModel.metadata.drop_all(db.engine)
    BaseModel.metadata.create_all(db.engine)
    seed_tipos_personal()
    seed_menus()

def init_db():
    import src.core.modelos  # Esto lo pongo para probar que el deploy cree las tablas
    BaseModel.metadata.create_all(db.engine)
    seed_tipos_personal()
    seed_menus()
    seed_Configuracion()