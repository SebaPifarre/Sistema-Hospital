from src.core.modelos.sector_related.cupos import Cupo
from src.core.modelos.sector_related.sector import Sector
from src.core.validaciones.utils import NUMERO_MAXIMO_POSTGRE
from sqlalchemy import select, func
from sqlalchemy.orm import joinedload
from src.core.database import db, commit
import logging
import math

logger = logging.getLogger(__name__)

FILTROS = {
    "sector": lambda v: (Cupo.id_sector == v),
    "comida": lambda v: (Cupo.id_tipo_comida == v)
}

class ServicioCupo:

    def buscar_cupos(criterios, sentido="asc", pagina=1, por_pagina=25):
        condiciones = [Sector.borrado_logico == False, Cupo.borrado_logico == False]
        for crit, valor in criterios.items():
            if (valor is not None and crit in FILTROS):
                condiciones.append(FILTROS[crit](valor))

        # Se pide ordenar por sector, lo uno con sectores para ordenar por nombre
        columna = Sector.nombre
        if (sentido == "desc"):
            columna = columna.desc()

        query = select(Cupo).join(Cupo.sector).where(*condiciones).order_by(columna, Cupo.id_tipo_comida)
        total = db.session.scalar(select(func.count()).select_from(query.order_by(None).subquery()))

        paginas = max(math.ceil(total / por_pagina), 1)
        pagina = min(pagina, paginas)
        cupos = db.session.scalars(query.options(joinedload(Cupo.sector), joinedload(Cupo.tipo_de_comida)).offset((pagina - 1) * por_pagina).limit(por_pagina)).all()

        return pagina, cupos, total, paginas

    def get_cupo_by_id(id):
        if (id > NUMERO_MAXIMO_POSTGRE):
            return None
        c = db.session.get(Cupo, id)
        if (c is None or c.borrado_logico == True or c.sector.borrado_logico == True):
            return None
        return c

    def get_cupo(id_sector, id_tipo_comida):
        return db.session.scalar(select(Cupo).where(Cupo.id_sector == id_sector, Cupo.id_tipo_comida == id_tipo_comida))

    def create_cupo(id_sector, id_tipo_comida, cantidad):
        # Como hago borrado logico, tengo que fijarme si no exisita ya, en ese caso lo restauro
        cupo = ServicioCupo.get_cupo(id_sector=id_sector, id_tipo_comida=id_tipo_comida)
        if (cupo is None):
            cupo = Cupo(id_sector=id_sector, id_tipo_comida=id_tipo_comida, cantidad_de_comensales=cantidad)
            db.session.add(cupo)
        else:
            cupo.cantidad_de_comensales = cantidad
            cupo.borrado_logico = False
        commit()
        logger.info("Cupo guardado (id=%s, sector=%s, comida=%s, cantidad=%s)", cupo.id, id_sector, id_tipo_comida, cantidad)
        return cupo

    def modify_cupo(id, id_sector, id_tipo_comida, cantidad):
        cupo = ServicioCupo.get_cupo_by_id(id)
        if (cupo is None):
            return None
        cupo.id_sector = id_sector
        cupo.id_tipo_comida = id_tipo_comida
        cupo.cantidad_de_comensales = cantidad
        commit()
        logger.info("Cupo modificado (id=%s, cantidad=%s)", id, cantidad)
        return cupo

    def delete_cupo(id):
        cupo = ServicioCupo.get_cupo_by_id(id)
        if (cupo is None):
            return False
        cupo.borrado_logico = True
        commit()
        logger.info("Cupo eliminado (id=%s)", id)
        return True
        