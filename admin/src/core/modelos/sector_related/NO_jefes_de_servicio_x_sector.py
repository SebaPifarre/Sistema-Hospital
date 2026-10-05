"""from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class JefeDeServicioXSector(BaseModel):
    __tablename__ = "jefes_de_servicio_x_sector"
    id_jefe_de_servicio: Mapped[int] = mapped_column()
    id_sector: Mapped[int] = mapped_column()
"""