from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class Estado(BaseModel):
    """
    Representa un estado utilizado en el circuito de pedidos.

    Permite identificar la situación de los pedidos y sus
    solicitudes nominadas mediante un nombre único.
    """
    
    __tablename__ = "estados"
    nombre: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    # nullable=False -> La columna no acepta NULL. Siempre hay que darle un valor a nombre.
    # unique=True -> La columna no acepta valores duplicados. Cada estado debe tener un nombre único.
