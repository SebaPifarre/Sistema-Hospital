from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class Mantenimiento(BaseModel):
    """
    Almacena la configuración del estado de mantenimiento del sistema.

    Permite indicar si el mantenimiento está activo y definir el
    mensaje que se mostrará mientras el sitio esté en mantenimiento.
    """
    
    __tablename__='Mantenimiento'
    mantenimiento_activo: Mapped[bool] = mapped_column(default=False)
    mensaje_mantenimiento: Mapped[str] = mapped_column(String(255), default="El sitio se encuentra en mantenimiento, espere por favor.")