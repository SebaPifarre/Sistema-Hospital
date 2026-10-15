from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase


class TipoPersonalHospital(BaseModel):
    """
    Representa un tipo de personal del hospital.

    Permite clasificar a las personas registradas según su
    condición, como Personal Fijo o Residente.
    """
    
    __tablename__ = "tipos_personal_hospital"
    nombre: Mapped[str] = mapped_column(String(100)) # Residente o personal fijo.
