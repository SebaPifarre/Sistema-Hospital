from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class Periodicidad(BaseModel):
    """
    Representa la periodicidad con la que se registra un pedido.

    Permite clasificar los pedidos según su frecuencia,
    como diaria, semanal o mensual.
    """
    
    __tablename__ = "periodicidades"
    nombre: Mapped[str] = mapped_column(String(100))