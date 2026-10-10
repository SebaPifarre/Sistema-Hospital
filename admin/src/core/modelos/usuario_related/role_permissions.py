from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase


class RolePermission(BaseModel):
    __tablename__ = "role_permissions"
    role_id: Mapped[int] = mapped_column()  # FK a la tabla de roles.
    permission_id: Mapped[int] = mapped_column()   # FK a la table de permisos,