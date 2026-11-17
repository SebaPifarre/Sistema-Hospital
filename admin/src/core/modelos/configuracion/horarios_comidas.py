from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String, Time
from datetime import datetime, time
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class HorariosComidas(BaseModel):
    """
    Almacena la configuración de los horarios de comidas.

    Permite definir los horarios de inicio y fin para cada comida del día.
    """
    __tablename__='HorariosComidas'
    horario_inicio: Mapped[time] = mapped_column(Time, nullable=False)
    horario_fin: Mapped[time] = mapped_column(Time, nullable=False)
    id_comida: Mapped[int]= mapped_column(nullable=False)