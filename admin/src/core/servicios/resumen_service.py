from sqlalchemy import select, func, and_, case, or_, not_
from src.core.database import db
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from src.core.servicios.servicio_roles import servicio_roles
from src.core.modelos.servicios_related.estados import Estado
from src.core.modelos.servicios_related.entregas import Entrega
from src.core.modelos.servicios_related.tipos_solicitud import TipoSolicitud
from src.core.modelos.comida_menu_related.menus import Menu;
from src.core.modelos.personal_hospital_related.tipos_personal_hospital import TipoPersonalHospital
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ResumenService:
    """
    Servicio encargado de generar resúmenes estadísticos e informes 
    de solicitudes y autorizaciones de comidas, aplicando filtros y 
    restricciones de seguridad por rol.
    """
    @staticmethod
    def existe_comida(tipo_comida):
        if isinstance(tipo_comida, int):
            res = db.session.execute(select(TipoDeComida.id).where(TipoDeComida.id == tipo_comida)).first()
        else:
            res = db.session.execute(select(TipoDeComida).where(func.lower(TipoDeComida.tipo)==func.lower(str(tipo_comida)))).first()
        if res:
            return True;
        return False;

    @staticmethod
    def existe_menu(tipo_menu):
            if isinstance(tipo_menu, int):
                res = db.session.execute(select(Menu.id).where(Menu.id == tipo_menu)).first()
            else:
                res=db.session.execute(select(Menu).where(func.lower(Menu.name)==func.lower(str(tipo_menu)))).first();
            if res:
                return True;
            return False;

    @staticmethod
    def existe_sector(sector):
            if isinstance(sector, int):
                res = db.session.execute(select(Sector.id).where(Sector.id == sector)).first()
            else:
                res=db.session.execute(select(Sector).where(func.lower(Sector.nombre)==func.lower(str(sector)))).first();
            if res:
                return True;
            return False;


    def _verificar_sector_jefe(self, usuario_id, sector_id):
        """
        Verifica si el usuario autenticado posee el rol de jefe de servicio.

        Si el usuario es un jefe de servicio, obtiene y retorna el identificador 
        de su sector asignado, sobrescribiendo el filtro de sector recibido.
        Caso contrario, retorna el sector provisto originalmente.

        Args:
            usuario_id (int): Identificador del usuario autenticado.
            sector_id (int | None): Identificador del sector solicitado originalmente.

        Returns:
            int | None: El identificador del sector correspondiente (forzado al del jefe 
            si aplica, o el original).
        """
        if usuario_id:
            usuario = servicio_roles.obtener_usuario_si_es_jefe(usuario_id)
            if usuario is not None:
                logger.info(f"Usuario {usuario_id} detectado como Jefe de Servicio. Sector filtrado forzado a ID: {usuario.sector_id}")
                return usuario.sector_id
        return sector_id

    def _configurar_agrupamiento(self, agrupar_por):
        """
        Configura las columnas de agrupación y los criterios de ordenamiento 
        según el parámetro especificado.

        Args:
            agrupar_por (str): Criterio de agrupación ('semana', 'mes', 'sector', 'tipo_comida', 'dia', 'tipo_solicitud').

        Returns:
            tuple: Una tupla que contiene:
                - columna (sqlalchemy.sql.elements.Label): Columna etiquetada para el agrupador.
                - criterio (sqlalchemy expression): Expresión o columna utilizada en la cláusula group_by.
        """
        if agrupar_por == 'semana':
            columna = func.to_char(Solicitud.fecha_para_retiro, 'IYYY"-W"IW').label('agrupador')
            criterio = columna
        elif agrupar_por == 'mes':
            columna = func.to_char(Solicitud.fecha_para_retiro, 'YYYY-MM').label('agrupador')
            criterio = columna
        elif agrupar_por == 'sector':
            columna = Sector.nombre.label('agrupador')
            criterio = Sector.nombre
        elif agrupar_por == 'tipo_comida':
            columna = TipoDeComida.tipo.label('agrupador')
            criterio = TipoDeComida.tipo
        elif agrupar_por == 'tipo_solicitud':
            columna = TipoSolicitud.nombre.label('agrupador')
            criterio = TipoSolicitud.nombre
        elif agrupar_por == 'condicion':
            columna = TipoSolicitud.nombre.label('agrupador')
            criterio = TipoSolicitud.nombre
        else: # 'dia' o por defecto
            columna = Solicitud.fecha_para_retiro.label('agrupador')
            criterio = Solicitud.fecha_para_retiro
            
        return columna, criterio

    def _aplicar_filtros(self, query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu):
     """
        Aplica los filtros de búsqueda y restricciones sobre la consulta de SQLAlchemy.

        Filtra por sector, rango de fechas de retiro, 
        tipo de comida y tipo de menú.

        Args:
            query : Consulta base de SQLAlchemy.
            sector_id (int | None): Identificador del sector para filtrar.
            fecha_desde (str | date | datetime | None): Fecha inicial del rango de retiro.
            fecha_hasta (str | date | datetime | None): Fecha final del rango de retiro.
            tipo_comida (str | None): Nombre o tipo de comida para filtrar.
            tipo_menu (int | str | None): Identificador del menú asociado.

        Returns:
            sqlalchemy.orm.Query: La consulta con los filtros aplicados.
     """
     if sector_id:
         query = query.where(Personal.sector_id == sector_id)
     if fecha_desde:
        # Si viene como texto, lo convertimos a date. Si ya es date o datetime, lo dejamos pasar.
        if isinstance(fecha_desde, str):
            fecha_desde = datetime.strptime(fecha_desde, "%Y-%m-%d").date()
        elif isinstance(fecha_desde, datetime):
            fecha_desde = fecha_desde.date()
        query = query.where(Solicitud.fecha_para_retiro >= fecha_desde)
     if fecha_hasta:
        if isinstance(fecha_hasta, str):
            fecha_hasta = datetime.strptime(fecha_hasta, "%Y-%m-%d").date()
        elif isinstance(fecha_hasta, datetime):
            fecha_hasta = fecha_hasta.date()
        query = query.where(Solicitud.fecha_para_retiro <= fecha_hasta)
     if tipo_comida:
        query = query.where(Solicitud.id_tipo_comida == tipo_comida)
     if tipo_menu:
        query = query.where(Solicitud.id_menu == tipo_menu)
     return query

    @staticmethod
    def _condiciones_categoria():
        """Devuelve condiciones excluyentes para clasificar las solicitudes."""
        es_residente = func.lower(TipoPersonalHospital.nombre) == "residente"
        tipo = func.lower(TipoSolicitud.nombre)
        es_regular = and_(not_(es_residente), tipo == "regular")
        es_excepcion = and_(not_(es_residente), tipo.in_(("excepcion", "excepción")))
        es_otro = and_(not_(es_residente), not_(or_(tipo == "regular", tipo.in_(("excepcion", "excepción")))))
        return es_regular, es_excepcion, es_residente, es_otro

    @staticmethod
    def _aplicar_condicion_categoria(query, condicion):
        """Filtra por categoría si se solicitó una; 'todas' no restringe."""
        valor = (condicion or "todas").strip().lower()
        regular, excepcion, residente, otro = ResumenService._condiciones_categoria()
        condiciones = {
            "regular": regular, "regulares": regular,
            "excepcion": excepcion, "excepciones": excepcion,
            "residente": residente, "residentes": residente,
            "otro": otro, "otros": otro,
        }
        if valor in ("todas", "todos", ""):
            return query
        if valor not in condiciones:
            raise ValueError("La condición debe ser todas, regulares, excepciones, residentes u otros.")
        return query.where(condiciones[valor])

    @staticmethod
    def _conteos_categoria():
        regular, excepcion, residente, otro = ResumenService._condiciones_categoria()
        return (
            func.count(case((regular, Solicitud.id))).label("regulares"),
            func.count(case((excepcion, Solicitud.id))).label("excepciones"),
            func.count(case((residente, Solicitud.id))).label("residentes"),
            func.count(case((otro, Solicitud.id))).label("otros"),
        )

    @staticmethod
    def _joins_resumen(query):
        return (
            query.join(Personal, Solicitud.id_personal == Personal.id)
            .outerjoin(Sector, Personal.sector_id == Sector.id)
            .join(TipoDeComida, Solicitud.id_tipo_comida == TipoDeComida.id)
            .join(TipoSolicitud, Solicitud.id_tipo_solicitud == TipoSolicitud.id)
            .join(TipoPersonalHospital, Personal.id_tipo_personal == TipoPersonalHospital.id)
        )

    def obtener_resumen(self, fecha_desde, fecha_hasta, sector_id, tipo_comida, tipo_menu, agrupar_por, usuario_id, condicion):
        """
        Genera un resumen consolidado y agrupado de las solicitudes de comidas.

        Aplica las verificaciones de rol (jefe de servicio), configura el agrupamiento 
        solicitado y procesa los filtros de búsqueda para retornar los totales ordenados 
        descendentemente.

        Args:
            fecha_desde (str | date | None): Fecha inicial para el filtrado de solicitudes.
            fecha_hasta (str | date | None): Fecha final para el filtrado de solicitudes.
            sector_id (int | None): Identificador del sector.
            tipo_comida (str | None): Tipo de comida seleccionado.
            tipo_menu (int | None): Identificador del menú.
            agrupar_por (str): Criterio de agrupación de los datos.
            usuario_id (int | None): Identificador del usuario autenticado para control de roles.

        Returns:
            list[dict]: Lista de diccionarios con la agrupación resultante y el total de solicitudes.
        """
        sector_id = self._verificar_sector_jefe(usuario_id, sector_id)
        columna_agrupador, criterio_group = self._configurar_agrupamiento(agrupar_por)
        columna_conteo = func.count(Solicitud.id).label('total')
        conteos_categoria = self._conteos_categoria()

        query = (
            select(columna_agrupador, *conteos_categoria, columna_conteo)
            .select_from(Solicitud)
            .where(Solicitud.borrado_logico.is_(False))
        )
        query = self._joins_resumen(query)
        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu)
        query = self._aplicar_condicion_categoria(query, condicion)
        query = query.group_by(criterio_group).order_by(columna_conteo.desc())

        resultados = db.session.execute(query).all()
        logger.info(f"Resumen de solicitudes generado exitosamente agrupado por '{agrupar_por}'. Total registros: {len(resultados)}")
        return [self._fila_conteos(fila) for fila in resultados]

    @staticmethod
    def _fila_conteos(fila):
        return {
            "agrupacion": str(fila.agrupador),
            "regulares": fila.regulares or 0,
            "excepciones": fila.excepciones or 0,
            "residentes": fila.residentes or 0,
            "otros": fila.otros or 0,
            "total": (
                fila.total if hasattr(fila, "total")
                else fila.comidas if hasattr(fila, "comidas")
                else fila.autorizados or 0
            ),
        }

    def obtener_resumen_autorizaciones(self, fecha_desde, fecha_hasta, sector_id, tipo_comida, tipo_menu, agrupar_por, condicion):
        """
        Genera un resumen comparativo entre solicitudes totales y autorizadas, agrupadas por criterio.

        Calcula el volumen total de solicitudes de comida frente a aquellas que se encuentran 
        en estado 'autorizado', calculando además la diferencia entre ambas métricas.

        Args:
            fecha_desde (str  | None): Fecha inicial para el filtrado.
            fecha_hasta (str  | None): Fecha final para el filtrado.
            sector_id (int | None): Identificador del sector.
            tipo_comida (str | None): Tipo de comida seleccionado.
            tipo_menu (int | None): Identificador del menú.
            agrupar_por (str): Criterio de agrupación de los datos.
            usuario_id (int | None, optional): Identificador del usuario autenticado. Defaults to None.

        Returns:
            list[dict]: Lista de diccionarios con el detalle de agrupaciones, total de solicitudes, 
            total autorizadas y la diferencia calculada.
        """
        columna_agrupador, criterio_group = self._configurar_agrupamiento(agrupar_por)

        total_solicitudes = func.count(Solicitud.id).label('comidas')
        total_autorizadas = func.count(
            case((func.lower(Estado.nombre) == 'autorizado', Solicitud.id), else_=None)
        ).label('autorizados')

        conteos_categoria = self._conteos_categoria()

        query = (
            select(columna_agrupador, *conteos_categoria, total_solicitudes, total_autorizadas)
            .select_from(Solicitud)
            .join(Estado, Solicitud.id_estado == Estado.id)
            .where(Solicitud.borrado_logico.is_(False))
        )
        query = self._joins_resumen(query)
        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu)
        query = self._aplicar_condicion_categoria(query, condicion)
        query = query.group_by(criterio_group).order_by(criterio_group)

        resultados = db.session.execute(query).all()
        logger.info(f"Resumen de autorizaciones generado exitosamente agrupado por '{agrupar_por}'. Total registros: {len(resultados)}")
        resumen_final = []
        for fila in resultados:
            fila_resumen = self._fila_conteos(fila)
            autorizados = fila.autorizados or 0
            fila_resumen.update({
                "total_solicitudes": fila.comidas or 0,
                "total_autorizadas": autorizados,
                "diferencia": (fila.comidas or 0) - autorizados,
            })
            resumen_final.append(fila_resumen)
        return resumen_final
        
    
    def obtener_resumen_entregas(self, fecha_desde, fecha_hasta, sector_id, tipo_comida, tipo_menu, agrupar_por, condicion):
        """
        Genera un resumen comparativo entre solicitudes autorizadas y entregadas, agrupadas por criterio.

        Calcula el volumen total de solicitudes autorizadas frente a aquellas que ya han sido 
        efectivamente entregadas, calculando además la diferencia entre ambas.

        Args:
            fecha_desde (str | None): Fecha inicial para el filtrado.
            fecha_hasta (str | None): Fecha final para el filtrado.
            sector_id (int | None): Identificador del sector.
            tipo_comida (str | None): Tipo de comida seleccionado.
            tipo_menu (int | None): Identificador del menú.
            agrupar_por (str): Criterio de agrupación de los datos.
            usuario_id (int | None, optional): Identificador del usuario autenticado. Defaults to None.

        Returns:
            list[dict]: Lista de diccionarios con el detalle de agrupaciones, total autorizadas, 
            total entregadas y la diferencia calculada.
        """

        columna_agrupador, criterio_group = self._configurar_agrupamiento(agrupar_por)
        total_autorizadas = func.count(
            case((func.lower(Estado.nombre) == 'autorizado', Solicitud.id), else_=None)
        ).label('autorizados')

        total_entregadas = func.count(case((and_(Entrega.id.isnot(None), Entrega.borrado_logico == False), Solicitud.id), else_=None)).label('entregados')
        conteos_categoria = self._conteos_categoria()
        query = (
            select(columna_agrupador, *conteos_categoria, total_autorizadas, total_entregadas)
            .select_from(Solicitud)
            .join(Estado, Solicitud.id_estado == Estado.id)
            .outerjoin(Entrega, Solicitud.id_entrega == Entrega.id)  # Outerjoin para no perder solicitudes sin entregar
            .where(Solicitud.borrado_logico.is_(False), func.lower(Estado.nombre) == 'autorizado')
        )
        query = self._joins_resumen(query)
        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu)
        query = self._aplicar_condicion_categoria(query, condicion)
        query = query.group_by(criterio_group).order_by(criterio_group)

        resultados = db.session.execute(query).all()
        logger.info(f"Resumen de entregas generado exitosamente agrupado por '{agrupar_por}'. Total registros: {len(resultados)}")
        resumen_final = []
        for fila in resultados:
            fila_resumen = self._fila_conteos(fila)
            autorizados = fila.autorizados or 0
            entregados = fila.entregados or 0
            fila_resumen.update({
                "total_autorizadas": autorizados,
                "total_entregadas": entregados,
                "diferencia": autorizados - entregados,
            })
            resumen_final.append(fila_resumen)
        return resumen_final

