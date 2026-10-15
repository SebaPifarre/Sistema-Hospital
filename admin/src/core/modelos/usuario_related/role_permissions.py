from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, ForeignKey, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase


class RolePermission(BaseModel):
    """
    Representa la asociación entre un rol y un permiso del sistema.

    Almacena los identificadores del rol y del permiso
    correspondientes a cada asociación.
    """

    __tablename__ = "role_permissions"
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id")
    )

    permission_id: Mapped[int] = mapped_column(
        ForeignKey("permissions.id")
    )