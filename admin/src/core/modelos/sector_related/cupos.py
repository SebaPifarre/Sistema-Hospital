from typing import TYPE_CHECKING
from src.core.database import BaseModel
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm  import Mapped, mapped_column, relationship

if TYPE_CHECKING:   # Es para que no marque sector en amarillo nomas
    from src.core.modelos.sector_related.sector import Sector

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