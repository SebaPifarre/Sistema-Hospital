from src.core.database import BaseModel
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.personal_hospital_related.personales import Personal
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String, ForeignKey, CheckConstraint
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase, relationship
from typing import Optional

# TODO: actualizar DNI de int a String para no tener problema con 00..

class Entrega(BaseModel):
    """
    Representa una entrega de comidas realizada por el Sector Comedor.

    Relaciona al usuario que registra la entrega y a la persona responsable
    de retirarla con el sector, tipo de comida y menú entregados.

    Una entrega tiene un único tipo de comida y menú; para entregar
    combinaciones distintas se deben registrar varias entregas.
    """
    __tablename__ = "entregas"

    __table_args__ = (
        CheckConstraint(
            "(id_responsable IS NOT NULL AND responsable_dni IS NULL "
            " AND responsable_nombre IS NULL AND responsable_apellido IS NULL) OR "
            "(id_responsable IS NULL AND responsable_dni IS NOT NULL "
            " AND responsable_nombre IS NOT NULL AND responsable_apellido IS NOT NULL)",
            name="ck_entrega_responsable_xor",
        ),
    )

    # usuario que carga la entrega
    usuario_que_entrega: Mapped[int] = mapped_column(ForeignKey("usuarios.id")) #fk al usuario del sector comedor que realiza la entrega
    # persona que retira las viandas
    id_responsable: Mapped[Optional[int]] = mapped_column(ForeignKey("personales.id"))  #fk al personal que retira la comida
    # una entrega tiene un unico tipo de comida y menu, si se quieren mezclar, hay que hacer varias entregas
    id_tipo_comida: Mapped[int] = mapped_column(ForeignKey("tipos_de_comida.id"), nullable=False) #fk al tipo de comida (desayuno, almuerzo, merienda, cena)
    # id_tipo_comida: Mapped[int] = mapped_column() #fk al tipo de comida que se entrega
     # en caso de que retire un tercero, guardo sus datos 
    responsable_nombre:  Mapped[Optional[str]] = mapped_column(String(100))
    responsable_apellido:  Mapped[Optional[str]] = mapped_column(String(100))
    responsable_dni:  Mapped[Optional[int]] = mapped_column()

    # ya NO me interesa el sector ? ni el id menu porque depende de cada solicitud
    # id_menu: Mapped[int] = mapped_column(ForeignKey("menus.id"), nullable=False) #fk al menu que se solicita
    # id_sector: Mapped[int] = mapped_column(ForeignKey("sectores.id")) # fk al sector de la entrega   
    # sector: Mapped["Sector"] = relationship()

    def to_dict(self):
        if self.id_responsable is not None:
                responsable = {"tipo": "personal", "person_id": self.id_responsable}
        else:
            responsable = {"tipo": "tercero", "dni": self.responsable_dni,
                            "nombre": self.responsable_nombre, "apellido": self.responsable_apellido}
        return {
            "id": self.id,
            "usuario_que_entrega": self.usuario_que_entrega,
            "id_responsable": self.id_responsable,
            "id_tipo_comida": self.id_tipo_comida,
            "responsable": responsable,
            # "id_menu": self.id_menu,
            #"id_sector": self.id_sector,
            "fecha": self.created_at.isoformat() if self.created_at else None,
        }

    