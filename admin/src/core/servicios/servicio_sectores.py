from src.core.modelos.sector_related.sector import Sector
from sqlalchemy import select
from src.core.database import db

class ServicioSector: # aca el modelo se comunica con la bd

    def get_all_sectores():
        return db.session.execute(select(Sector)).scalars().all()

    def get_sector_by_id(id):
        return db.session.get(Sector, id)

    def create_sector(nombre, descripcion):
        sector_nuevo = Sector(nombre=nombre, descripcion = descripcion)
        db.session.add(sector_nuevo)
        db.session.commit()
        return sector_nuevo

    