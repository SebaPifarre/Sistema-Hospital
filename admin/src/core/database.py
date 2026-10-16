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
    borrado_logico: Mapped[bool] = mapped_column(default=False)  # Campo para borrado lógico
    __abstract__ = True


def reset_db():
    import src.core.modelos
    from src.core.seed import(
        seed_tipos_personal, 
        seed_menus, 
        seed_tipos_de_comida, 
        seed_roles, 
        seed_admin, 
        seed_permisos, 
        seed_permisos_admin,
        seed_estados,
        seed_periodicidades,
        seed_tipos_solicitud,
        seed_sectores_prueba,
        seed_jefes_servicio, 
        seed_personal_pruebas,
        seed_cupos_pruebas,
        seed_usuario_servicio_alimentacion
    ) 

    BaseModel.metadata.drop_all(db.engine)
    init_db()
    BaseModel.metadata.create_all(db.engine)

    seed_tipos_personal()
    seed_menus()
    seed_tipos_de_comida()
    seed_roles()

    seed_estados()
    seed_periodicidades()
    seed_tipos_solicitud()
    
    seed_admin()
    seed_permisos()
    seed_permisos_admin()

    seed_Configuracion()

    seed_sectores_prueba()
    seed_jefes_servicio()
    seed_personal_pruebas()
    seed_cupos_pruebas()
    seed_usuario_servicio_alimentacion()

def init_db():
    import src.core.modelos  # Esto lo pongo para probar que el deploy cree las tablas
    from src.core.seed import seed_tipos_personal, seed_menus, seed_tipos_de_comida, seed_Configuracion, seed_Periodicidad, seed_Estado, seed_roles, seed_permisos_admin,seed_permisos,seed_admin, seed_permisos_roles
    from src.core.seed import (
        seed_tipos_personal,
        seed_menus, 
        seed_tipos_de_comida, 
        seed_roles, 
        seed_admin, 
        seed_permisos, 
        seed_permisos_admin, 
        seed_estados,
        seed_periodicidades,
        seed_tipos_solicitud,
        seed_sectores_prueba,
        seed_jefes_servicio, 
        seed_personal_pruebas,
        seed_cupos_pruebas,
        seed_usuario_servicio_alimentacion
    )

    BaseModel.metadata.create_all(db.engine)

    seed_tipos_personal()
    seed_menus()
    seed_tipos_de_comida()
    seed_roles()

    seed_estados()
    seed_periodicidades()
    seed_tipos_solicitud()

    seed_admin()
    seed_permisos()
    seed_permisos_admin()

    seed_Configuracion()
    seed_Estado()
    seed_Periodicidad()
    seed_permisos_roles()
    
    seed_sectores_prueba()
    seed_jefes_servicio()
    seed_personal_pruebas()
    seed_cupos_pruebas()
    seed_usuario_servicio_alimentacion()
