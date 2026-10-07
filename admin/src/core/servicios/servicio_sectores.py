from flask import jsonify
from src.core.modelos.sector_related.sector import Sector
from sqlalchemy import select
from src.core.database import db

class ServicioSector:

    def get_all_sectores():
        return db.session.execute(select(Sector)).scalars().all()

    def get_sector_by_id(id):
        return db.session.get(Sector, id)

    