from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class pedido(BaseModel):
    __tablename__ = "pedidos"
    id_periodicidad: Mapped[int] = mapped_column() #fk a la perioricidad ??
    fecha_inicio: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    fecha_fin: Mapped[datetime | None] = mapped_column(DateTime, nullable = True)
    id_sector: Mapped[int] = mapped_column() #fk al sector perteneciente
    id_estado: Mapped[int] = mapped_column() #fk al estado del pedido
    #id_jefe_de_servicio: Mapped[int] = mapped_column() #fk al jefe de servicio que realiza el pedido????