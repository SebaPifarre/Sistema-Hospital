from typing import TYPE_CHECKING
from src.core.database import BaseModel
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm  import Mapped, mapped_column, relationship

if TYPE_CHECKING:   # Es para que no marque sector en amarillo nomas
    from src.core.modelos.sector_related.sector import Sector
    from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida


class Cupo(BaseModel):
    """
    Representa el cupo de comensales asignado a un sector.

    Define la cantidad máxima de solicitudes regulares permitidas
    para una combinación de sector y tipo de comida.

    Cada sector puede tener un único cupo por tipo de comida.
    """
    
    __tablename__ = "cupos"
    __table_args__ = (UniqueConstraint("id_sector", "id_tipo_comida"),)
    id_sector: Mapped[int] = mapped_column(ForeignKey("sectores.id")) #fk al sector perteneciente
    id_tipo_comida: Mapped[int] = mapped_column(ForeignKey("tipos_de_comida.id")) #fk al tipo de comida perteneciente
    cantidad_de_comensales: Mapped[int] = mapped_column()

    sector: Mapped["Sector"] = relationship(back_populates="cupos")
    tipo_de_comida: Mapped["TipoDeComida"] = relationship()

    def to_dict(self):
        """
        Convierte los datos de un cupo en un diccionario.

        Incluye los ids del sector y del tipo de comida junto con sus nombres,
        si el sector está activo (un cupo de un sector inactivo no se puede modificar)
        y las fechas de creación y modificación.

        Returns:
            dict: Diccionario con el id del cupo, el sector, el tipo de comida,
                la cantidad de comensales, el estado del sector y las fechas.
        """
        return {
            "id": self.id,
            "id_sector": self.id_sector,
            "sector": self.sector.nombre,
            "sector_activo": self.sector.activo,
            "id_tipo_comida": self.id_tipo_comida,
            "comida": self.tipo_de_comida.tipo,
            "cantidad": self.cantidad_de_comensales,
            "fecha_creacion": self.created_at.isoformat(),
            "fecha_modificacion": self.updated_at.isoformat()
        }

