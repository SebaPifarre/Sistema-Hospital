from src.core.database import BaseModel
from sqlalchemy import String
from sqlalchemy.orm  import Mapped, mapped_column

class Sector(BaseModel):
    __tablename__ = "sectores"
    nombre: Mapped[str] = mapped_column(String(100))  
    descripcion: Mapped[str] = mapped_column(String(200))
   # activo: Mapped[bool] = mapped_column()
   
    def to_dict(self):
        return {"id": self.id, "nombre": self.nombre, "descripcion": self.descripcion}