from admin.src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase
from core.modelos import TipoPersonal, Sector, Menu 

class Personal(BaseModel):
    __tablename__ = "personales"
    dni: Mapped[int] = mapped_column()
    nombre: Mapped[str] = mapped_column(String(100))
    apellido: Mapped[int] = mapped_column(String(100))

    id_tipo_personal: Mapped[int] = mapped_column() # FK a su tipo (residente o personal fijo)

     # Chequear si esto está bien (tipo x el 'opcional')
    sector_id: Mapped[int] = mapped_column(nullable=True)  # FK a la tabla de sectores (si o si personal fijo, residentes opcional).

    menu_id: Mapped[int] = mapped_column() # FK a la tabla de menus

    activo: Mapped[bool] = mapped_column()
    

