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
    """
    Agrupa las consultas y modificaciones de sectores en la bd

    Ninguna funcion valida reglas de negocio, eso lo hace validador_sector antes de llamarlas
    """

    def get_all_sectores():
        """
        Trae todos los sectores que no estan borrado

        Returns:
            lista de sectores
        """
        return db.session.scalars(select(Sector).where(Sector.borrado_logico == False)).all()

    def get_all_sectores_activos():
        """
        Trae solo los sectores activos y no borrados

        Returns:
            lista de sectores activos
        """
        return db.session.scalars(select(Sector).where(and_(Sector.borrado_logico == False), Sector.activo == True)).all()

    def get_sector_by_id(id):
        """
        Busca un sector por id sin contar los borrados

        Args:
            id: id del sector

        Returns:
            el sector, o None si no existe o esta borrado
        """
        if (id > NUMERO_MAXIMO_POSTGRE):
            return None
        aux = db.session.get(Sector, id)
        if (aux is None or aux.borrado_logico == True):
            return None
        return aux

    def get_sector_by_nombre(nombre):
        """
        Busca un sector por nombre, se usa para chequear nombres repetidos

        Args:
            nombre: nombre a buscar

        Returns:
            el sector con ese nombre, o None si no hay ninguno sin borrar
        """
        aux = db.session.scalar(select(Sector).where(func.lower(Sector.nombre) == func.lower(nombre), Sector.borrado_logico == False))   # no distingue mayusculas de minusculas
        if (aux is None or aux.borrado_logico == True):
            return None
        return aux

    def get_jefes_del_sector(id_sector):
        """
        Trae los jefes de sector asociados a un sector

        Args:
            id_sector: id del sector

        Returns:
            lista de usuarios ordenada por apellido y nombre
        """
        if (id_sector > NUMERO_MAXIMO_POSTGRE):
            return []
        return db.session.scalars(select(Usuario).where(Usuario.sector_id == id_sector, Usuario.borrado_logico == False)
                                  .order_by(Usuario.apellido, Usuario.nombre)).all()

    def get_jefes_disponibles():
        """
        Trae los jefes de servicio que todavia no tienen sector, son los que se pueden agregar en el form

        Returns:
            lista de usuarios ordenada por apellido y nombre
        """
        return db.session.scalars(select(Usuario).join(Usuario.tipo_usuario)
                                  .where(Rol.rol == "Jefe de Servicio", Usuario.sector_id.is_(None), Usuario.borrado_logico == False)
                                  .order_by(Usuario.apellido, Usuario.nombre)).all()

    def get_jefes_con_sector():
        """
        Trae los jefes de servicio que ya tienen sector

        Returns:
            lista de usuarios ordenada por apellido y nombre
        """
        return db.session.scalars(select(Usuario).join(Usuario.tipo_usuario)
                                  .where(Rol.rol == "Jefe de Servicio", Usuario.sector_id.is_not(None), Usuario.borrado_logico == False)
                                  .order_by(Usuario.apellido, Usuario.nombre)).all()

    def get_jefes_por_sector(ids_sectores):
        """
        Trae los jefes de varios sectores en una sola consulta, asi el listado no hace una por fila

        Args:
            ids_sectores: ids de los sectores de la pagina actual

        Returns:
            diccionario {id_sector: lista de jefes}, los sectores sin jefes no aparecen
        """
        jefes = db.session.scalars(select(Usuario).where(Usuario.sector_id.in_(ids_sectores), Usuario.borrado_logico == False)
                                   .order_by(Usuario.apellido, Usuario.nombre)).all()
        por_sector = {}
        for j in jefes:
            por_sector.setdefault(j.sector_id, []).append(j)
        return por_sector

    
    def create_sector(nombre, descripcion, jefes):
        """
        Crea un sector y le asocia los jefes elegidos

        Args:
            nombre: nombre del sector ya validado
            descripcion: descripcion del sector
            jefes: ids de los jefes de servicio a asociar

        Returns:
            el sector creado
        """
        sector_nuevo = Sector(nombre=nombre, descripcion = descripcion)
        db.session.add(sector_nuevo)
        db.session.flush()  # gaurda sin cerrar la transaccion
        ServicioSector.asociate_jefes_de_servicio(sector_nuevo.id, jefes)
        commit()
        logger.info("Sector creado (id=%s)", sector_nuevo.id)
        return sector_nuevo

    def get_jefes_by_id(ids):
        """
        Trae los usuarios no borrados con esos ids

        Args:
            ids: lista de ids de usuarios

        Returns:
            lista de usuarios encontrados
        """
        ids = [i for i in ids if 0 < i <= NUMERO_MAXIMO_POSTGRE]
        return db.session.scalars(select(Usuario).where(Usuario.id.in_(ids), Usuario.borrado_logico == False)).all()
        
    def asociate_jefes_de_servicio(id_sector, ids_jefes):
        """
        Deja al sector con exactamente los jefes recibidos, los q no estaban y 
        se agregaron y saca los que estaban y no estan en la lista

        Args:
            id_sector: id del sector
            ids_jefes: ids de los jefes que tienen que quedar en el sector
        """
        for jefe in ServicioSector.get_jefes_del_sector(id_sector):
            if (jefe.id not in ids_jefes):
                jefe.sector_id = None
        for jefe in ServicioSector.get_jefes_by_id(ids_jefes):
            jefe.sector_id = id_sector

    def delete_sector(id):
        """
        Hace el borrado logico de un sector

        Args:
            id: id del sector

        Returns:
            True si lo borro, False si no existia o ya estaba borrado
        """
        sector_eliminar = ServicioSector.get_sector_by_id(id)
        if sector_eliminar is None:
            return False
        sector_eliminar.borrado_logico = True
        commit()
        return True

    def modify_sector(id, nombre, descripcion, jefes):
        """
        Modifica nombre, descripcion y jefes de un sector

        Args:
            id: id del sector
            nombre: nombre nuevo, ya validado
            descripcion: descripcion nueva
            jefes: ids de los jefes que tienen que quedar, los que no vengan se desasocian

        Returns:
            el sector modificado, o None si no existe
        """
        sector_modificar = ServicioSector.get_sector_by_id(id)
        if sector_modificar is None or sector_modificar.borrado_logico == True:
            return None
        sector_modificar.nombre = nombre
        sector_modificar.descripcion = descripcion
        ServicioSector.asociate_jefes_de_servicio(sector_modificar.id, jefes)
        commit()
        return sector_modificar

    def deactivate_sector(id_sector):
        """
        Desactiva un sector

        Args:
            id_sector: id del sector

        Returns:
            el sector, o None si no existe o ya estaba inactivo
        """
        sector = ServicioSector.get_sector_by_id(id_sector)
        if sector is None or sector.activo == False:
            return None
        sector.activo = False
        commit()
        return sector

    def activate_sector(id_sector):
        """
        Activa un sector

        Args:
            id_sector: id del sector

        Returns:
            el sector, o None si no existe o ya estaba activo
        """
        sector = ServicioSector.get_sector_by_id(id_sector)
        if sector is None or sector.activo == True:
            return None
        sector.activo = True
        commit()
        return sector

    def sector_tiene_usuarios(id_sector):
        """
        Se fija si el sector tiene algun usuario no borrado asociado

        Args:
            id_sector: id del sector

        Returns:
            True si tiene, False si no
        """
        return db.session.scalar(select(exists().where(and_(Usuario.sector_id == id_sector, Usuario.borrado_logico == False))))

    def sector_tiene_pedidos(id_sector):
        """
        Se fija si el sector tiene algun pedido no borrado, sin que importe la fecha

        Args:
            id_sector: id del sector

        Returns:
            True si tiene, False si no
        """
        return db.session.scalar(select(exists().where(and_(Pedido.id_sector == id_sector, Pedido.borrado_logico == False))))

    def buscar_sector(criterios, orden="nombre", sentido="asc", pagina=1, por_pagina=25):
        """
        Busca sectores no borrados aplicando filtros, orden y paginacion

        Args:
            criterios: diccionario con los filtros "nombre", "activo" y "jefe", los que valen None se ignoran
            orden: "nombre" o "fecha", cualquier otro valor ordena por nombre
            sentido: "asc" o "desc"
            pagina: pagina pedida, si se pasa de la ultima devuelve la ultima
            por_pagina: cantidad de sectores por pagina

        Returns:
            tupla (pagina, sectores, total, paginas) con la pagina que se devolvio, los sectores de esa pagina,
            el total de resultados y la cantidad de paginas
        """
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