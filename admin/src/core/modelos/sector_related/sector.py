from src.core.database import BaseModel, ValidacionException
from sqlalchemy import String
from sqlalchemy.orm  import Mapped, mapped_column

class Sector(BaseModel):
    __tablename__ = "sectores"
    nombre: Mapped[str] = mapped_column(String(100))  
    descripcion: Mapped[str] = mapped_column(String(200))
   # activo: Mapped[bool] = mapped_column()
   
    def validar(nombre, descripcion):
        errores = {}
        if (len(nombre) < 1 or len(nombre) > 100):
            errores["nombre"] = "El nombre debe tener entre uno y cien caracteres"
        if (len(descripcion) > 200):
            errores["descripcion"] = "La descripcion no puede tener mas de 200 caraceteres"
        if (errores):
            raise ValidacionException(errores);

    def to_dict(self):
        return {"id": self.id, "nombre": self.nombre, "descripcion": self.descripcion}