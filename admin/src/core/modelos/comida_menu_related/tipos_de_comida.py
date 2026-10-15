from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class TipoDeComida(BaseModel):
    """
    Representa un tipo de comida disponible en el sistema.

    Permite identificar las comidas ofrecidas por el Servicio de
    Alimentación: desayuno, almuerzo, merienda y cena.
    """
    
    __tablename__ = "tipos_de_comida"
    tipo: Mapped[str] = mapped_column(String(100))  # Desayuno, Almuerzo, Cena, Merienda.