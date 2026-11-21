from src.core.database import BaseModel
from src.core.utils.hora_local import a_hora_local
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.personal_hospital_related.personales import Personal
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import JSON, DateTime, func, String, ForeignKey, CheckConstraint, false
from datetime import datetime
from sqlalchemy.orm  import Mapped, mapped_column, DeclarativeBase, relationship
from typing import Optional

class Entrega(BaseModel):
    """
    Representa una entrega de comidas realizada por el Sector Comedor.

    Relaciona al usuario que registra la entrega y a la persona responsable
    de retirarla con el tipo de comida entregada.

    Una entrega tiene un único tipo de comida; para entregar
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
    # una entrega tiene un unico tipo de comida, si se quieren mezclar, hay que hacer varias entregas
    id_tipo_comida: Mapped[int] = mapped_column(ForeignKey("tipos_de_comida.id"), nullable=False) #fk al tipo de comida (desayuno, almuerzo, merienda, cena)
    # id_tipo_comida: Mapped[int] = mapped_column() #fk al tipo de comida que se entrega
     # en caso de que retire un tercero, guardo sus datos 
    responsable_nombre:  Mapped[Optional[str]] = mapped_column(String(100))
    responsable_apellido:  Mapped[Optional[str]] = mapped_column(String(100))
    responsable_dni:  Mapped[Optional[str]] = mapped_column(String(8))  # string para no perder ceros a la izquierda

    # anulacion: una entrega cargada por error se anula (no se borra). Las solicitudes vuelven a quedar
    # sin entregar (id_entrega en None), asi que todo lo que se calcula a partir de ellas (ya_entregada,
    # resumenes, reportes) queda bien sin tocar nada. Como las solicitudes dejan de apuntar a la entrega,
    # las personas que tenia se guardan aca para no perder la trazabilidad.
    anulada: Mapped[bool] = mapped_column(default=False, server_default=false())
    anulada_en: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    usuario_que_anula: Mapped[Optional[int]] = mapped_column(ForeignKey("usuarios.id"))
    personas_anuladas: Mapped[Optional[list]] = mapped_column(JSON)

    # ya NO me interesa el sector ? ni el id menu porque depende de cada solicitud
    # id_menu: Mapped[int] = mapped_column(ForeignKey("menus.id"), nullable=False) #fk al menu que se solicita
    # id_sector: Mapped[int] = mapped_column(ForeignKey("sectores.id")) # fk al sector de la entrega   
    # sector: Mapped["Sector"] = relationship()

    # personal registrado que retira (None si retira un tercero)
    responsable: Mapped[Optional["Personal"]] = relationship("Personal")
    # solicitudes entregadas: cada una es una persona de la entrega, con su menu
    solicitudes: Mapped[list["Solicitud"]] = relationship("Solicitud", order_by="Solicitud.id")

    def personas_actuales(self):
        """
        Las personas que reciben la comida en esta entrega, a partir de sus solicitudes.

        Returns:
            list[dict]: Por cada persona: person_id, dni (texto), sector_id, nombre, apellido
            y el menú de su solicitud. Son datos simples, que también sirven para guardar en JSON.
        """
        return [
            {
                "person_id": s.id_personal,
                "dni": str(s.personal.dni),
                "sector_id": s.id_sector,
                "nombre": s.personal.nombre,
                "apellido": s.personal.apellido,
                "menu": {"id": s.id_menu, "nombre": s.menu.name},
            }
            for s in self.solicitudes
        ]

    def to_dict(self):
        """
        Convierte la entrega en un diccionario.

        Incluye el responsable del retiro (personal registrado o tercero) y
        las personas incluidas, cada una con el menú de su solicitud autorizada.
        Si la entrega fue anulada, las personas salen de lo que se guardó al anularla.

        Returns:
            dict: Diccionario con los datos de la entrega.
        """
        if self.id_responsable is not None:
            responsable = {"tipo": "personal", "person_id": self.id_responsable,
                           "dni": str(self.responsable.dni), "nombre": self.responsable.nombre,
                           "apellido": self.responsable.apellido}
        else:
            responsable = {"tipo": "tercero", "dni": self.responsable_dni,
                           "nombre": self.responsable_nombre, "apellido": self.responsable_apellido}
        personas = (self.personas_anuladas or []) if self.anulada else self.personas_actuales()
        return {
            "id": self.id,
            "usuario_que_entrega": self.usuario_que_entrega,
            "id_tipo_comida": self.id_tipo_comida,
            "responsable": responsable,
            "personas": personas,
            "fecha": a_hora_local(self.created_at).isoformat() if self.created_at else None,
            "anulada": self.anulada,
            "anulada_en": a_hora_local(self.anulada_en).isoformat() if self.anulada_en else None,
        }

    