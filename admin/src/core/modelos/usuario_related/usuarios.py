from src.core.modelos.usuario_related.roles import Rol
from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, ForeignKey, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase, relationship

class Usuario(BaseModel):
    """
    Representa una cuenta de usuario de la aplicación.

    Almacena los datos personales, credenciales de acceso
    y rol asignado al usuario.

    Permite asociar un sector cuando el usuario pertenece
    al rol Jefe de Servicio.
    """

    __tablename__ = "usuarios"
    rol_id: Mapped[int] = mapped_column(ForeignKey("roles.id"))  # FK a la tabla de roles.
    correo_electronico: Mapped[str] = mapped_column(String(100))  
    nombre:  Mapped[str] = mapped_column(String(100))
    apellido:  Mapped[str] = mapped_column(String(100))
    dni:  Mapped[int] = mapped_column()
    contrasenia:  Mapped[str] = mapped_column(String())
    bloqueado: Mapped[bool] = mapped_column(default=False)
    # Chequear si esto está bien (tipo x el 'opcional')
    sector_id: Mapped[int] = mapped_column(ForeignKey("sectores.id"), nullable=True)  # FK a la tabla de sectores, solo para JDS.

    tipo_usuario: Mapped["Rol"] = relationship()
