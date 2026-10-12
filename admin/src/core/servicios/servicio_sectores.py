from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.sector_related.cupos import Cupo
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from sqlalchemy import select, func
from src.core.database import db, commit

class ServicioSector: # aca el modelo se comunica con la bd

    def get_all_sectores():
        return db.session.scalars(select(Sector).where(Sector.borrado_logico == False)).all()

    def get_sector_by_id(id):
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

    def buscar_sector(nombre="", sentido="asc", pagina=1, por_pagina=25):
        # autoscape hace que se tome % y asi como texto
        query = select(Sector).where(Sector.borrado_logico == False, 
                                     Sector.nombre.icontains(nombre, autoescape=True))
        query = query.order_by(Sector.nombre, Sector.id)

        total = db.session.scalar(
            select(func.count())
            .select_from(query.order_by(None)
                         .subquery()))

        
        # Aplicar paginacion
        offset = (pagina - 1) * por_pagina
        sectores = db.session.scalars(query.offset(offset).limit(por_pagina)).all()
        return sectores, total