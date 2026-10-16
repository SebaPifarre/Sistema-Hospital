from src.core.modelos.usuario_related.roles import Rol
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.usuario_related.usuarios import Usuario
from src.core.modelos.servicios_related.pedido import Pedido
from src.core.validaciones.utils import NUMERO_MAXIMO_POSTGRE
from sqlalchemy import select, func, and_, exists, false
from src.core.database import db, commit
import logging
import math

logger = logging.getLogger(__name__)

FILTROS = {
    "nombre": lambda v: (Sector.nombre.icontains(v, autoescape=True)),
    "activo": lambda v: (Sector.activo == v),
    "jefe": lambda v: (Sector.id.in_(select(Usuario.sector_id).where(Usuario.id == v, Usuario.borrado_logico == False)))
                        if (0 < v <= NUMERO_MAXIMO_POSTGRE) else false()
}

ORDENES = {
    "nombre": Sector.nombre,
    "fecha": Sector.created_at,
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

    def get_jefes_del_sector(id_sector):
        if (id_sector > NUMERO_MAXIMO_POSTGRE):
            return []
        return db.session.scalars(select(Usuario).where(Usuario.sector_id == id_sector, Usuario.borrado_logico == False)
                                  .order_by(Usuario.apellido, Usuario.nombre)).all()

    def get_jefes_disponibles():
        return db.session.scalars(select(Usuario).join(Usuario.tipo_usuario)
                                  .where(Rol.rol == "Jefe de Servicio", Usuario.sector_id.is_(None), Usuario.borrado_logico == False)
                                  .order_by(Usuario.apellido, Usuario.nombre)).all()

    def get_jefes_con_sector():
        return db.session.scalars(select(Usuario).join(Usuario.tipo_usuario)
                                  .where(Rol.rol == "Jefe de Servicio", Usuario.sector_id.is_not(None), Usuario.borrado_logico == False)
                                  .order_by(Usuario.apellido, Usuario.nombre)).all()

    def get_jefes_por_sector(ids_sectores):
        jefes = db.session.scalars(select(Usuario).where(Usuario.sector_id.in_(ids_sectores), Usuario.borrado_logico == False)
                                   .order_by(Usuario.apellido, Usuario.nombre)).all()
        por_sector = {}
        for j in jefes:
            por_sector.setdefault(j.sector_id, []).append(j)
        return por_sector

    
    def create_sector(nombre, descripcion, jefes):
        sector_nuevo = Sector(nombre=nombre, descripcion = descripcion)
        db.session.add(sector_nuevo)
        db.session.flush()  # gaurda sin cerrar la transaccion
        ServicioSector.asociate_jefes_de_servicio(sector_nuevo.id, jefes)
        commit()
        logger.info("Sector creado (id=%s)", sector_nuevo.id)
        return sector_nuevo

    def get_jefes_by_id(ids):
        ids = [i for i in ids if 0 < i <= NUMERO_MAXIMO_POSTGRE]
        return db.session.scalars(select(Usuario).where(Usuario.id.in_(ids), Usuario.borrado_logico == False)).all()
        
    def asociate_jefes_de_servicio(id_sector, ids_jefes):
        for jefe in ServicioSector.get_jefes_del_sector(id_sector):
            if (jefe.id not in ids_jefes):
                jefe.sector_id = None
        for jefe in ServicioSector.get_jefes_by_id(ids_jefes):
            jefe.sector_id = id_sector

    def delete_sector(id):
        sector_eliminar = ServicioSector.get_sector_by_id(id)
        if sector_eliminar is None:
            return False
        sector_eliminar.borrado_logico = True
        commit()
        return True

    def modify_sector(id, nombre, descripcion, jefes):
        sector_modificar = ServicioSector.get_sector_by_id(id)
        if sector_modificar is None or sector_modificar.borrado_logico == True:
            return None
        sector_modificar.nombre = nombre
        sector_modificar.descripcion = descripcion
        ServicioSector.asociate_jefes_de_servicio(sector_modificar.id, jefes)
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

    def sector_tiene_usuarios(id_sector):
        return db.session.scalar(select(exists().where(and_(Usuario.sector_id == id_sector, Usuario.borrado_logico == False))))

    def sector_tiene_pedidos(id_sector):
        return db.session.scalar(select(exists().where(and_(Pedido.id_sector == id_sector, Pedido.borrado_logico == False))))

    def buscar_sector(criterios, orden="nombre", sentido="asc", pagina=1, por_pagina=25):
        condiciones = [Sector.borrado_logico == False]
        for criterio, valor in criterios.items():
            if (valor is not None and criterio in FILTROS):
                condiciones.append(FILTROS[criterio](valor))

        columna = ORDENES.get(orden, Sector.nombre)
        if sentido == "desc":
            columna = columna.desc()

        query = select(Sector).where(*condiciones).order_by(columna, Sector.id)

        total = db.session.scalar(
            select(func.count())
            .select_from(query.order_by(None).subquery()))

        # Aplicar paginacion
        paginas = max(math.ceil(total / por_pagina), 1)
        pagina = min(pagina, paginas)
        sectores = db.session.scalars(query.offset((pagina - 1) * por_pagina).limit(por_pagina)).all()
        return pagina, sectores, total, paginas