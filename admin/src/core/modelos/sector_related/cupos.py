from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class Cupo(BaseModel):
    __tablename__ = "cupos"
    id_sector: Mapped[int] = mapped_column() #fk al sector perteneciente
    id_tipo_comida: Mapped[int] = mapped_column() #fk al tipo de comida perteneciente
    cantidad_de_comensales: Mapped[int] = mapped_column()
    #activo: Mapped[bool] = mapped_column()