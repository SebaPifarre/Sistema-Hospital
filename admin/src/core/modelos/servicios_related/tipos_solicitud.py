from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase


class TipoSolicitud(BaseModel):
    """
    Representa la clasificación de una solicitud nominada.

    Permite identificar si una solicitud corresponde al cupo
    Regular del sector o si fue registrada por Excepción.
    """
    
    __tablename__ = "tipos_solicitud"
    nombre: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)