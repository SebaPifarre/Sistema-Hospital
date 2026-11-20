from datetime import datetime, date

from sqlalchemy import (
    String,
    Date,
    DateTime,
    ForeignKey
)

from sqlalchemy.orm import Mapped, mapped_column

from src.core.database import BaseModel


class PermisoOperacionPedido(BaseModel):

    __tablename__ = "permisos_operacion_pedido"

    # Iddentifica el permiso temporal
    token: Mapped[str] = mapped_column( 
        String(64),
        unique=True,
        nullable=False
    )

    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id"),
        nullable=False
    )

    # Indica si quiere crear-modiicar o eliminar.
    operacion: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    pedido_id: Mapped[int | None] = mapped_column(
        ForeignKey("pedidos.id"),
        nullable=True
    )

    fecha_inicio: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    fecha_fin: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    fecha_apertura: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    # Guarda el momento exacto del horario de corte.
    fecha_corte: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    # Guarda el horario de corte más 10 min.
    fecha_vencimiento: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )


    # Indica si el permio está activo, utilizando o cancelado.
    estado: Mapped[str] = mapped_column(
        String(20),
        default="activo",
        nullable=False
    )