from src.core.modelos.servicios_related.estados import Estado
from src.core.modelos.sector_related.sector import Sector
from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String, Index, ForeignKey, text
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase, relationship
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.core.modelos.servicios_related.solicitudes import Solicitud

class Pedido(BaseModel):
    """
    Representa un pedido de comidas realizado por un sector del hospital.

    Almacena su periodicidad, período, sector y estado, junto con
    las solicitudes nominadas que lo componen.

    Permite registrar un motivo de rechazo cuando corresponda
    y evita la existencia de más de un pedido para un mismo
    sector y fecha de inicio.
    """

    __tablename__ = "pedidos"

    # Restricción: No registrar más de un pedido activo para el mismo sector y fecha de inicio.
    # Es un índice único parcial para que los pedidos borrados lógicamente no la bloqueen.
    __table_args__ = (
        Index(
            "uq_pedido_sector_fecha", "id_sector", "fecha_inicio",
            unique=True, postgresql_where=text("borrado_logico = false"),
        ),
    )

    id_periodicidad: Mapped[int] = mapped_column(ForeignKey("periodicidades.id")) #fk a la perioricidad 
    fecha_inicio: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    fecha_fin: Mapped[datetime | None] = mapped_column(DateTime, nullable = True)
    id_sector: Mapped[int] = mapped_column(ForeignKey("sectores.id"), nullable=False) #fk al sector perteneciente
    id_estado: Mapped[int] = mapped_column(ForeignKey("estados.id"), nullable=False) #fk al estado del pedido
        
    solicitudes: Mapped[list["Solicitud"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan"
    )

    motivo_rechazo: Mapped[str|None] = mapped_column(String(500), nullable=True)


    sector: Mapped["Sector"] = relationship("Sector")
    estado: Mapped["Estado"] = relationship("Estado")

    def to_dict(self):
        """
        Convierte un pedido y sus solicitudes nominadas en un diccionario.

        Incluye los identificadores del pedido, sector, estado y
        periodicidad, las fechas del período y la lista de solicitudes
        serializadas mediante sus respectivos métodos to_dict().

        Returns:
            dict: Diccionario con los datos del pedido y sus solicitudes.
        """
        
        return {
            "id": self.id,
            "motivo_rechazo": self.motivo_rechazo,
            "id_sector": self.id_sector,
            "id_estado": self.id_estado,
            "id_periodicidad": self.id_periodicidad,
            "fecha_inicio": self.fecha_inicio,
            "fecha_fin": self.fecha_fin,

            # Las tengo que mostrar por fecha, tipo de comida, orden (-> ampliación de la etapa 2)
            "solicitudes": [
                solicitud.to_dict() 
                for solicitud in sorted ( # Ordeba por esos 3 criterios de abajo.
                    self.solicitudes,

                    # lambda parametros: expresion
                    key = lambda s: ( # Sintaxis para customizar el ordenamiento de sorted(). (Se loopea sobre cada solicitud s, es pasada a lambda como s, y lambda calcula)
                        s.fecha_para_retiro,
                        s.id_tipo_comida,
                        s.orden
                    )
                )
                if not solicitud.borrado_logico
            ]
        }