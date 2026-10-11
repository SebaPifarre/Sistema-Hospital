from src.core.modelos.usuario_related.roles import Rol
from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, ForeignKey, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase, relationship

class Usuario(BaseModel):
    __tablename__ = "usuarios"
    rol_id: Mapped[int] = mapped_column(ForeignKey("roles.id"))  # FK a la tabla de roles.
    correo_electronico: Mapped[str] = mapped_column(String(100))  
    nombre:  Mapped[str] = mapped_column(String(100))
    apellido:  Mapped[str] = mapped_column(String(100))
    dni:  Mapped[int] = mapped_column()
    contrasenia:  Mapped[str] = mapped_column(String())
    eliminado:  Mapped[bool] = mapped_column()
    bloqueado: Mapped[bool] = mapped_column(default=False)
    # Chequear si esto está bien (tipo x el 'opcional')
    sector_id: Mapped[int] = mapped_column(nullable=True)  # FK a la tabla de sectores, solo para JDS.

    tipo_usuario: Mapped["Rol"] = relationship()
