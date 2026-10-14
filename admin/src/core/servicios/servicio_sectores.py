from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.sector_related.cupos import Cupo
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from sqlalchemy import select, func, and_
from src.core.database import db, commit
import math

NUMERO_MAXIMO_POSTGRE = 2147483647

FILTROS = {
    "nombre": lambda v: (Sector.nombre.icontains(v, autoescape=True)),
    "activo": lambda v: (Sector.activo == v)
}

class ServicioSector: # aca el modelo se comunica con la bd

    def get_all_sectores():
        return db.session.scalars(select(Sector).where(Sector.borrado_logico == False)).all()

    def get_all_sectores_activos():
        return db.session.scalars(select(Sector).where(and_(Sector.borrado_logico == False), Sector.activo == True)).all()

    def get_sector_by_id(id):
        if (id > NUMERO_MAXIMO_POSTGRE):
            return None
        aux = db.session.get(Sector, id)
        if (aux is None or aux.borrado_logico == True):
            return None
        return aux

    def get_sector_by_nombre(nombre):
        aux = db.session.scalar(select(Sector).where(func.lower(Sector.nombre) == func.lower(nombre), Sector.borrado_logico == False))   # no distingue mayusculas de minusculas
        if (aux is None or aux.borrado_logico == True):
            return None
        return aux

    def create_sector(nombre, descripcion, cupos):
        sector_nuevo = Sector(nombre=nombre, descripcion = descripcion)
        tipos_de_comida = db.session.scalars(select(TipoDeComida).where(TipoDeComida.borrado_logico == False)).all()
        sector_nuevo.cupos = [Cupo(id_tipo_comida = t.id, cantidad_de_comensales = cupos[t.id]) for t in tipos_de_comida]
        db.session.add(sector_nuevo)
        commit()
        return sector_nuevo

    def delete_sector(id):
        sector_eliminar = ServicioSector.get_sector_by_id(id)
        if sector_eliminar is None:
            return False
        sector_eliminar.borrado_logico = True;
        commit()
        return True

    def modify_sector(id, nombre, descripcion, cupos):
        sector_modificar = ServicioSector.get_sector_by_id(id)
        if sector_modificar is None or sector_modificar.borrado_logico == True:
            return None
        sector_modificar.nombre = nombre
        sector_modificar.descripcion = descripcion
        existentes = {c.id_tipo_comida: c for c in sector_modificar.cupos}
        for id_tipo_comida, cantidad in cupos.items():
            if id_tipo_comida in existentes:
                existentes[id_tipo_comida].cantidad_de_comensales = cantidad
            else:   # el sector todavia no tenia cupo para esa comida
                sector_modificar.cupos.append(Cupo(id_tipo_comida = id_tipo_comida, cantidad_de_comensales = cantidad))
        commit()
        return sector_modificar

    def deactivate_sector(id_sector):
        sector = ServicioSector.get_sector_by_id(id_sector)
        if sector is None or sector.activo == False:
            return None
        sector.activo = False
        commit()
        return sector

    def activate_sector(id_sector):
        sector = ServicioSector.get_sector_by_id(id_sector)
        if sector is None or sector.activo == True:
            return None
        sector.activo = True
        commit()
        return sector

    def buscar_sector(criterios, pagina=1, por_pagina=25):
        condiciones = [Sector.borrado_logico == False]
        for criterio, valor in criterios.items():
            if (valor is not None and criterio in FILTROS):
                condiciones.append(FILTROS[criterio](valor))

        query = select(Sector).where(*condiciones)
        query = query.order_by(Sector.nombre, Sector.id)

        total = db.session.scalar(
            select(func.count())
            .select_from(query.order_by(None)
                         .subquery()))

        # Aplicar paginacion
        paginas = max(math.ceil(total / por_pagina), 1)
        pagina = min(pagina, paginas)
        sectores = db.session.scalars(query.offset((pagina - 1) * por_pagina).limit(por_pagina)).all()
        return pagina, sectores, total, paginas