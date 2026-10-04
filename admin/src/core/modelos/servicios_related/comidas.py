"""from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class comidas(BaseModel):
    __tablename__ = "comidas"
    id_entrega: Mapped[int | None] = mapped_column(nullable=True) #fk a la entrega que pertenece la solicitud
    id_solicitud: Mapped[int] = mapped_column() #fk a la solicitud que pertenece la comida
    fecha_para_retiro: Mapped[datetime] = mapped_column()"""