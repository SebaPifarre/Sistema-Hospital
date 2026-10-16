from src.core.database import BaseModel
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.personal_hospital_related.personales import Personal
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String, ForeignKey
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase, relationship


class Entrega(BaseModel):
    __tablename__ = "entregas"
    # usuario que carga la entrega
    usuario_que_entrega: Mapped[int] = mapped_column("usuarios.id") #fk al usuario del sector comedor que realiza la entrega
    # persona que retira las viandas
    id_responsable: Mapped[int] = mapped_column("personales.id") #fk al personal que retira la comida
    # una entrega tiene un unico tipo de comida y menu, si se quieren mezclar, hay que hacer varias entregas
    id_tipo_comida: Mapped[int] = mapped_column(ForeignKey("tipos_de_comida.id"), nullable=False) #fk al tipo de comida (desayuno, almuerzo, merienda, cena)
    # id_tipo_comida: Mapped[int] = mapped_column() #fk al tipo de comida que se entrega
    id_menu: Mapped[int] = mapped_column(ForeignKey("menus.id"), nullable=False) #fk al menu que se solicita
    id_sector: Mapped[int] = mapped_column(ForeignKey("sectores.id")) # fk al sector de la entrega
   
    sector: Mapped["Sector"] = relationship()
    