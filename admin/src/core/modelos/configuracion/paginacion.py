from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class Paginacion(BaseModel):
    """
    Almacena la configuración de paginación del sistema.

    Define la cantidad de elementos que se muestran por página
    en los listados de la aplicación.
    """
    
    __tablename__='Paginacion'
    elementos_por_pagina: Mapped[int] = mapped_column( default=25)
    