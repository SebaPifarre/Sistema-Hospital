from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import BaseModel

class HistorialAutorizacion(BaseModel):
    """
    Registra cada cambio de estado de una solicitud al autorizar o corregir un pedido.

    Guarda quién hizo el cambio, el estado anterior y el nuevo.
    La fecha y hora quedan en created_at (heredado de BaseModel).
    """

    __tablename__ = "historial_autorizaciones"

    id_solicitud: Mapped[int] = mapped_column(ForeignKey("solicitudes.id"), nullable=False)
    id_usuario: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    id_estado_anterior: Mapped[int] = mapped_column(ForeignKey("estados.id"), nullable=False)
    id_estado_nuevo: Mapped[int] = mapped_column(ForeignKey("estados.id"), nullable=False)

    solicitud = relationship("Solicitud")
    usuario = relationship("Usuario")