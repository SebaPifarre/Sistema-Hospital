from typing import TYPE_CHECKING
from src.core.database import BaseModel
from sqlalchemy import String
from sqlalchemy.orm  import Mapped, mapped_column, relationship

if TYPE_CHECKING:   # Es para que no marque cupos en amarillo nomas
    from src.core.modelos.sector_related.cupos import Cupo


class Sector(BaseModel):
    __tablename__ = "sectores"
    nombre: Mapped[str] = mapped_column(String(100))  
    descripcion: Mapped[str] = mapped_column(String(200))
    activo: Mapped[bool] = mapped_column(default=True)
    
    cupos: Mapped[list["Cupo"]] = relationship( back_populates="sector")
   
    def to_dict(self):
        return {"id": self.id, "nombre": self.nombre, "descripcion": self.descripcion, "estado": "activo" if self.activo else "inactivo"}