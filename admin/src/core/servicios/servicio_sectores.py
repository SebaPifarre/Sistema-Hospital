from src.core.modelos.sector_related.sector import Sector
from sqlalchemy import select
from src.core.database import db

class ServicioSector: # aca el modelo se comunica con la bd

    def get_all_sectores():
        return db.session.scalars(select(Sector).where(Sector.activo)).all()

    def get_sector_by_id(id):
        return db.session.get(Sector, id)

    def create_sector(nombre, descripcion):
        sector_nuevo = Sector(nombre=nombre, descripcion = descripcion)
        db.session.add(sector_nuevo)
        db.session.commit()
        return sector_nuevo

    def delete_sector(id):
        sector_eliminar = db.session.get_sector_by_id(id)
        if sector_eliminar is None:
            return False
        sector_eliminar.activo = False;
        db.session.commit()
        return True

    def modify_sector(id, nombre, descripcion):
        sector_modificar = db.session.get_sector_by_id(id)
        if sector_modificar is None:
            return None
        sector_modificar.nombre = nombre
        sector_modificar.descripcion = descripcion
        db.session.commit()
        return sector_modificar