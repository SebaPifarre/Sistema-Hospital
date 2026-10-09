from src.core.database import BaseModel
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase

class estados(BaseModel):
    __tablename_ = "estados"
    nombre: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)