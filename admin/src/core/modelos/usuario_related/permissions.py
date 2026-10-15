from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class Permission(BaseModel):
    """
    Representa un registro de permisos del sistema.

    Almacena el valor del atributo rol definido actualmente
    en el modelo.
    """
    
    __tablename__ = "permissions"
    rol: Mapped[str] = mapped_column(String(100)) 