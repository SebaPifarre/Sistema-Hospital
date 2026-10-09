from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class solicitudes(BaseModel):
    __tablename__ = "solicitudes"
    id_personal: Mapped[int] = mapped_column() #fk al personal al que pertenece la solicitud
    id_pedido: Mapped[int] #fk al pedido al que pertenece la solicitud
    id_tipo_comida: Mapped[int] = mapped_column() #fk al tipo de comida que se solicita
    id_menu: Mapped[int] = mapped_column() #fk al menu que se solicita
    id_estado: Mapped[int] = mapped_column() #fk al estado de la solicitud
    id_tipo_solicitud: Mapped[int] = mapped_column() #fk al tipo de solicitud
    id_entrega: Mapped[int | None] = mapped_column(nullable=True) #fk a la entrega que pertenece la solicitud
    fecha_para_retiro: Mapped[datetime] = mapped_column() #fecha en que se retira la 
