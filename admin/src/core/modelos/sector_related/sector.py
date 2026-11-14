from typing import TYPE_CHECKING
from src.core.database import BaseModel
from sqlalchemy import String
from sqlalchemy.orm  import Mapped, mapped_column, relationship

if TYPE_CHECKING:   # Es para que no marque cupos en amarillo nomas
    from src.core.modelos.sector_related.cupos import Cupo


class Sector(BaseModel):
    """
    Representa un sector o servicio del hospital.

    Almacena su nombre, descripción y estado de actividad,
    junto con los cupos de comida que tiene asignados.
    """

    __tablename__ = "sectores"
    nombre: Mapped[str] = mapped_column(String(100))  
    descripcion: Mapped[str] = mapped_column(String(200))
    activo: Mapped[bool] = mapped_column(default=True)
    es_residentes: Mapped[bool] = mapped_column(default=False)
    
    cupos: Mapped[list["Cupo"]] = relationship( back_populates="sector")
   
    def to_dict(self):
        """
        Convierte los datos de un sector en un diccionario.

        Incluye su identificador, nombre, descripción y estado
        de actividad representado como 'activo' o 'inactivo'.

        Returns:
            dict: Diccionario con los datos del sector, sin fecha de creacion y modificacion.
        """
        return {"id": self.id, "nombre": self.nombre, "descripcion": self.descripcion, "estado": "activo" if self.activo else "inactivo", "es_residentes": self.es_residentes}

    def to_dict_completo(self):
        """
        Convierte los datos de un sector en un diccionario.

        Incluye su identificador, nombre, descripción y estado
        de actividad representado como 'activo' o 'inactivo', fecha de creacion y modificacion.

        Returns:
            dict: Diccionario con los datos del sector completos.
        """
        return {**self.to_dict(), "fecha_creacion": self.created_at.isoformat(), "fecha_modificacion": self.updated_at.isoformat()}