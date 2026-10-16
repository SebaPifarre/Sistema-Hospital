from src.core.database import BaseModel
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.servicios_related.entregas import Entrega
from sqlalchemy import Table, Column, ForeignKey, select, func, UniqueConstraint
from sqlalchemy.orm import Mapped, relationship


class EntregasPersonas(BaseModel):
    """
    Representa a una persona incluida en una entrega de comidas.

    Relaciona una entrega con el personal que recibe la comida e impide
    registrar a la misma persona más de una vez dentro de una entrega.
    """
    __tablename__ = "entregas_personas"
    __table_args__ = (UniqueConstraint("id_entrega", "id_personal"),)
    id_entrega = Column(ForeignKey("entregas.id"), nullable=False)
    id_personal = Column(ForeignKey("personales.id"), nullable=False)    # no repite persona dentro de la misma entrega

    entrega: Mapped["Entrega"] = relationship("Entrega")
    persona: Mapped["Personal"] = relationship("Personal")
 