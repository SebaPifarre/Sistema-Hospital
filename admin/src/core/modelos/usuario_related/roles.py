from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase


class Rol(BaseModel):
    """
    Representa un rol de usuario dentro del sistema.

    Permite identificar los distintos perfiles de acceso,
    como Administrador, Jefe de Servicio, Servicio de
    Alimentación y Sector Comedor.
    """
    
    __tablename__ = "roles"
    rol: Mapped[str] = mapped_column(String(50)) # Jefe de Servicio, Servicio Alimentación, Sector Comedor, Admin.