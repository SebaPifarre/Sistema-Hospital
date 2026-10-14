from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from typing import TYPE_CHECKING
from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String, UniqueConstraint, ForeignKey
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase, relationship
if TYPE_CHECKING:   # solo para el editor; evita el import circular con pedido.py
    from src.core.modelos.servicios_related.pedido import Pedido

class Solicitud(BaseModel):
    __tablename__ = "solicitudes"

    # Retsriccion: 
    # No registra más de una vez una solicitud para persona-sector-fecha-tipo_comida
    __table_args__ = ( #__table_args__ es donde pongo configuración a nivel tabla (como restricciones, por ej).
        UniqueConstraint(
            "id_personal", "id_sector", "fecha_para_retiro", "id_tipo_comida",
            name="uq_solicitud_personal_sector_fecha_tipo_comida",
        ),
    )

    id_sector: Mapped[int] = mapped_column(ForeignKey("sectores.id"), nullable=False) #fk al sector al que pertenece la solicitud

    id_personal: Mapped[int] = mapped_column(ForeignKey("personales.id"), nullable=False) #fk al personal al que pertenece la solicitud

    id_pedido: Mapped[int] = mapped_column(ForeignKey("pedidos.id"), nullable=False) #fk al pedido al que pertenece la solicitud

    id_tipo_comida: Mapped[int] = mapped_column(ForeignKey("tipos_de_comida.id"), nullable=False) #fk al tipo de comida que se solicita

    id_menu: Mapped[int] = mapped_column(ForeignKey("menus.id"), nullable=False) #fk al menu que se solicita

    id_estado: Mapped[int] = mapped_column(ForeignKey("estados.id"), nullable=False) #fk al estado de la solicitud

    id_tipo_solicitud: Mapped[int] = mapped_column(ForeignKey("tipos_solicitud.id"), nullable=False) #fk al tipo de solicitud

    id_entrega: Mapped[int | None] = mapped_column(ForeignKey("entregas.id"), nullable=True) #fk a la entrega que pertenece la solicitud

    fecha_para_retiro: Mapped[datetime] = mapped_column(nullable=False) #fecha en que se retira la 

    # Relationships
    tipo_comida: Mapped["TipoDeComida"] = relationship()
    pedido: Mapped["Pedido"] = relationship(back_populates="solicitudes")

    def to_dict(self):
        return {
            "id": self.id,
            "id_sector": self.id_sector,
            "id_estado": self.id_estado,
            "id_personal": self.id_personal,
            "fecha_para_retiro": self.fecha_para_retiro,
            "id_menu": self.id_menu,
            "id_entrega": self.id_entrega,
            "id_tipo_comida": self.id_tipo_comida,
            "id_tipo_solicitud": self.id_tipo_solicitud,
        }