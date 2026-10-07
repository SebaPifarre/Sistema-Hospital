from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class Sector(BaseModel):
    __tablename__ = "sectores"
    nombre: Mapped[str] = mapped_column(String(100))  
    descripcion: Mapped[str] = mapped_column(String(200))
   # activo: Mapped[bool] = mapped_column()
    
    def to_dict(self):
        return {"id": self.id, "nombre": self.nombre, "descripcion": self.descripcion}