from admin.src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class roles(BaseModel):
    rol: Mapped[str] = mapped_column(String(50)) # Jefe de Servicio, Servicio Alimentación, Sector Comedor, Admin.