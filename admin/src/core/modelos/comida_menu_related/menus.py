from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase


class Menu(BaseModel):
    """
    Representa un tipo de menú disponible en el sistema.

    Almacena el nombre y la descripción del menú, utilizado para
    identificar la alimentación correspondiente a cada solicitud.
    """
    
    __tablename__ = "menus"
    name: Mapped[str] = mapped_column(String(255))
    descripcion: Mapped[str] = mapped_column(String(255))
    