from src.core.modelos.personal_hospital_related.tipos_personal_hospital import TipoPersonalHospital
from typing import Optional, TYPE_CHECKING

from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, ForeignKey, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase, relationship

if TYPE_CHECKING: # Solo para que visual no ponga Sector en amarillo
    from src.core.modelos.sector_related.sector import Sector

class Personal(BaseModel):
    """
    Representa a una persona registrada en el sistema hospitalario.

    Almacena sus datos personales, tipo de personal, sector asociado
    y menú asignado.

    El sector puede ser opcional para el personal de tipo Residente,
    mientras que el Personal Fijo debe pertenecer a un sector.
    """

    __tablename__ = "personales"
    dni: Mapped[int] = mapped_column(unique=True)
    nombre: Mapped[str] = mapped_column(String(100))
    apellido: Mapped[str] = mapped_column(String(100))

    id_tipo_personal: Mapped[int] = mapped_column(ForeignKey("tipos_personal_hospital.id")) # FK a su tipo (residente o personal fijo)
    tipo_personal: Mapped["TipoPersonalHospital"] = relationship("TipoPersonalHospital")
     # Chequear si esto está bien (tipo x el 'opcional')
    sector_id: Mapped[int | None] = mapped_column(ForeignKey("sectores.id"))  # FK a la tabla de sectores (si o si personal fijo, residentes opcional).
    sector: Mapped[Optional["Sector"]] = relationship("Sector")

    menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id")) # FK a la tabla de menus

    activo: Mapped[bool] = mapped_column(default=True)

    tipo_personal: Mapped["TipoPersonalHospital"] = relationship()

    def to_dict(self):
        return {"id": self.id, "dni": self.dni, "nombre": self.nombre, "apellido": self.apellido,
                "tipo": {"id": self.tipo_personal.id, "nombre": self.tipo_personal.nombre},
                "sector": {"id": self.sector.id, "nombre": self.sector.nombre} if self.sector else None,
                "menu_id": self.menu_id, "estado": "activo" if self.activo else "inactivo"}
