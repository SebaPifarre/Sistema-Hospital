from src.core.database import BaseModel
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.servicios_related.entregas import Entrega
from sqlalchemy import Table, Column, ForeignKey, select, func
from sqlalchemy.orm import Mapped, relationship


class EntregasPersonas(BaseModel):
    __tablename__ = "entregas_personas",
    id_entrega = Column(ForeignKey("entregas.id"), primary_key=True),
    id_personal = Column(ForeignKey("personales.id"), primary_key=True),    # no repite persona dentro de la misma entrega

    entrega: Mapped["Entrega"] = relationship("Entrega")
    persona: Mapped["Personal"] = relationship("Personal")
 