from sqlalchemy import select
from src.core.database import db

from src.core.modelos.servicios_related.pedido import Pedido
from src.core.modelos.servicios_related.estados import Estado
from src.core.modelos.servicios_related.perioricidad import Periodicidad
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.servicios_related.tipos_solicitud import TipoSolicitud 
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.sector_related.cupos import Cupo
from src.core.modelos.personal_hospital_related.personales import Personal


class ServicioPedido: # aca el modelo se comunica con la bd

    def _es_residente(persona) -> bool:
        if persona.tipo_personal == "Residente":
            return True
        
        
    def _chequear_personal(session, solicitudes: list[dict], sector) -> dict[int, Personal]:

        '''
        Solicitudes tiene la forma: 
        solicitud = [
            {"id_personal": 1, "tipo_comida": "almuerzo"},
            {"id_personal": 1, "tipo_comida": "cena"},
            {"id_personal": 2, "tipo_comida": "cena"},
            y así...
        ]'''

        # Esto elimina repetidos, siguiendo lo de arriba, me queda {1, 2} y no {1, 1, 2}.
        ids = {s["id_personal"] for s in solicitudes} # De cada solicitud s todo el id_personal.
        personal = {

        }

    def get_all_sectores():
        return db.session.scalars(select(Sector).where(Sector.activo)).all()

    def get_sector_by_id(id):
        aux = db.session.get(Sector, id)
        if (aux is None or aux.activo == False):
            return None
        return aux

    def create_sector(nombre, descripcion):
        sector_nuevo = Sector(nombre=nombre, descripcion = descripcion)
        db.session.add(sector_nuevo)
        db.session.commit()
        return sector_nuevo

    def delete_sector(id):
        sector_eliminar = ServicioSector.get_sector_by_id(id)
        if sector_eliminar is None:
            return False
        sector_eliminar.activo = False;
        db.session.commit()
        return True

    def modify_sector(id, nombre, descripcion):
        sector_modificar = ServicioSector.get_sector_by_id(id)
        if sector_modificar is None:
            return None
        sector_modificar.nombre = nombre
        sector_modificar.descripcion = descripcion
        db.session.commit()
        return sector_modificar