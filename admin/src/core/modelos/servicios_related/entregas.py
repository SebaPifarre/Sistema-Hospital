from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class entregas(BaseModel):
    """
    Representa una entrega de comida registrada en el sistema.

    Almacena los identificadores de la persona que realiza
    la entrega, la persona que recibe la comida y el tipo
    de comida entregada.
    """
    
    _tablename_ = "entregas"
    id_personal_que_entrega: Mapped[int] = mapped_column() #fk al personal del sector comedor que realiza la entrega
    id_tipo_comida: Mapped[int] = mapped_column() #fk al tipo de comida que se entrega
    id_personal_que_recibe: Mapped[int] = mapped_column() #fk al personal que recibe la comida