from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from src.core.modelos.servicios_related.estados import Estado
from src.core.modelos.comida_menu_related.menus import Menu
from src.core.modelos.servicios_related.tipos_solicitud import TipoSolicitud
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String, Index, ForeignKey, text
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase, relationship
from typing import TYPE_CHECKING
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
if TYPE_CHECKING:
    from src.core.modelos.servicios_related.pedido import Pedido

class Solicitud(BaseModel):
    """
    Representa una solicitud nominada de comida perteneciente a un pedido.

    Relaciona a una persona con el sector, fecha de retiro, tipo de
    comida y menú solicitado.

    Almacena el estado individual de autorización, la clasificación
    de la solicitud como Regular o Excepción y su posible entrega.

    Impide registrar más de una solicitud para la misma combinación
    de persona, fecha de retiro y tipo de comida.
    """

    __tablename__ = "solicitudes"

    # Retsriccion: 
    # No registra más de una vez una solicitud para persona-fecha-tipo_comida.
    # No incluye el sector: cada persona pertenece a un único sector, así que una persona
    # tiene como máximo una solicitud activa por fecha y tipo de comida (la entrega depende de esto).
    # Es un índice único parcial: las solicitudes borradas lógicamente (al borrar su pedido) no cuentan.
    __table_args__ = ( #__table_args__ es donde pongo configuración a nivel tabla (como restricciones, por ej).
        Index(
            "uq_solicitud_personal_fecha_tipo_comida",
            "id_personal", "fecha_para_retiro", "id_tipo_comida",
            unique=True, postgresql_where=text("borrado_logico = false"),
        ),
    )
    orden: Mapped[int] = mapped_column(nullable=False) #orden de la solicitud dentro del pedido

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
    estado: Mapped["Estado"] = relationship("Estado")
    menu: Mapped["Menu"] = relationship("Menu")
    tipo_solicitud: Mapped["TipoSolicitud"] = relationship("TipoSolicitud")
    personal: Mapped["Personal"] = relationship("Personal")

    def to_dict(self):
        """
        Convierte una solicitud nominada en un diccionario.

        Incluye los identificadores de la solicitud, sector, estado,
        persona, menú, tipo de comida, tipo de solicitud y entrega,
        junto con la fecha prevista para el retiro.

        Returns:
            dict: Diccionario con los datos de la solicitud.
        """
        
        return {
            "id": self.id,
            "orden": self.orden,
            "id_sector": self.id_sector,
            "id_estado": self.id_estado,
            "id_personal": self.id_personal,
            "fecha_para_retiro": self.fecha_para_retiro,
            "id_menu": self.id_menu,
            "id_entrega": self.id_entrega,
            "id_tipo_comida": self.id_tipo_comida,
            "id_tipo_solicitud": self.id_tipo_solicitud,
        }