from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String, Integer
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class Paginacion(BaseModel):
    __tablename__='Paginacion'
    elementos_por_pagina: Mapped[int] = mapped_column(Integer, default=25)
    