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
    """
    Agrupa las consultas y modificaciones de cupos en la bd
    """

    def buscar_cupos(criterios, sentido="asc", pagina=1, por_pagina=25):
        """
        Busca cupos con filtros, orden y paginacion. Excluye los eliminados logicamente
        y los de sectores eliminados o inactivos

        Args:
            criterios: dict con sector y comida (ids). Un valor None no filtra por ese campo
            sentido: "asc" o "desc", ordena por nombre del sector y despues por tipo de comida
            pagina: numero de pagina, desde 1. Si se pasa de la ultima devuelve la ultima
            por_pagina: cantidad de resultados por pagina

        Returns:
            Una tupla (pagina, cupos, total, paginas) con la pagina devuelta, los cupos de esa pagina,
            el total de resultados y la cantidad de paginas
        """
        condiciones = [Sector.borrado_logico == False, Cupo.borrado_logico == False, Sector.activo == True]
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

    def buscar_cupos_por_sector(nombre=None, sentido="asc", pagina=1, por_pagina=25):

        # Agregue este para que la paginacion sea por sectores y no por cupo, y para que se devuelvan tambien los sectores sin cupo
        condiciones = [Sector.borrado_logico == False, Sector.activo == True, Sector.es_residentes == False]

        if (nombre):   # Si se esta buscando por nombre
            condiciones.append(Sector.nombre.ilike(f"%{nombre}%"))

        if (sentido == "asc"):
            orden = Sector.nombre
        else:
            orden = Sector.nombre.desc()

        query = select(Sector).where(*condiciones).order_by(orden);
        total = db.session.scalar(select(func.count()).select_from(query.order_by(None).subquery()))
        paginas = max(math.ceil(total / por_pagina), 1)
        pagina = min(pagina, paginas)

        sectores = db.session.scalars(query.offset((pagina - 1) * por_pagina).limit(por_pagina)).all()
        ids = [s.id for s in sectores]
        cupos = db.session.scalars(select(Cupo).where(Cupo.id_sector.in_(ids), Cupo.borrado_logico == False)).all()
        return pagina, sectores, {(c.id_sector, c.id_tipo_comida): c for c in cupos}, total, paginas


    def get_cupo_by_id(id):
        """
        Obtiene un cupo a partir de su ID

        Args:
            id: ID del cupo que se desea consultar

        Returns:
            El cupo, o None si no existe, fue eliminado logicamente, su sector fue eliminado
            o el ID se pasa del maximo de postgres
        """
        if (id > NUMERO_MAXIMO_POSTGRE):
            return None
        c = db.session.get(Cupo, id)
        if (c is None or c.borrado_logico == True or c.sector.borrado_logico == True):
            return None
        return c

    def get_cupo(id_sector, id_tipo_comida):
        """
        Devuelve el cupo de un sector y tipo de comida, o None

        Incluye a los eliminados logicamente, porque la combinacion sector y tipo de comida
        es unica en la base de datos

        Args:
            id_sector: ID del sector
            id_tipo_comida: ID del tipo de comida

        Returns:
            El cupo, o None si no existe
        """
        return db.session.scalar(select(Cupo).where(Cupo.id_sector == id_sector, Cupo.id_tipo_comida == id_tipo_comida))

    def create_cupo(id_sector, id_tipo_comida, cantidad):
        """
        Crea un cupo con datos ya validados

        Si ya existia un cupo eliminado logicamente para ese sector y tipo de comida, se reutiliza
        su fila con la cantidad nueva, porque la combinacion es unica

        Args:
            id_sector: ID del sector
            id_tipo_comida: ID del tipo de comida
            cantidad: cantidad de comensales

        Returns:
            El cupo creado
        """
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
        """
        Actualiza los datos de un cupo

        Args:
            id: ID del cupo que se desea modificar
            id_sector: ID del sector
            id_tipo_comida: ID del tipo de comida
            cantidad: cantidad de comensales

        Returns:
            El cupo actualizado, o None si no existe
        """
        cupo = ServicioCupo.get_cupo_by_id(id)
        if (cupo is None):
            return None
        cupo.id_sector = id_sector
        cupo.id_tipo_comida = id_tipo_comida
        cupo.cantidad_de_comensales = cantidad
        commit()
        logger.info("Cupo modificado (id=%s, cantidad=%s)", id, cantidad)
        return cupo

    """

    Josue dijo que no va

    def delete_cupo(id):
        
        Da de baja logica al cupo

        Args:
            id: ID del cupo que se desea eliminar

        Returns:
            True si se elimino, False en caso contrario (no existe o ya estaba eliminado)
        
        cupo = ServicioCupo.get_cupo_by_id(id)
        if (cupo is None):
            return False
        cupo.borrado_logico = True
        commit()
        logger.info("Cupo eliminado (id=%s)", id)
        return True
    """
        