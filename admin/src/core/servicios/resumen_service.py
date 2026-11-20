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
    Genera resúmenes agrupados de solicitudes, autorizaciones y entregas de comidas.

    Aplica filtros por sector, fechas, comida, menú y categoría de solicitud. En
    los resúmenes generales también restringe el sector para usuarios jefes.
    """
    @staticmethod
    def existe_comida(tipo_comida):
        """Indica si existe un tipo de comida por ID entero o nombre, sin distinguir mayúsculas."""
        if isinstance(tipo_comida, int):
            res = db.session.execute(select(TipoDeComida.id).where(TipoDeComida.id == tipo_comida)).first()
        else:
            res = db.session.execute(select(TipoDeComida).where(func.lower(TipoDeComida.tipo)==func.lower(str(tipo_comida)))).first()
        if res:
            return True;
        return False;

    @staticmethod
    def existe_menu(tipo_menu):
            """Indica si existe un menú por ID entero o nombre, sin distinguir mayúsculas."""
            if isinstance(tipo_menu, int):
                res = db.session.execute(select(Menu.id).where(Menu.id == tipo_menu)).first()
            else:
                res=db.session.execute(select(Menu).where(func.lower(Menu.name)==func.lower(str(tipo_menu)))).first();
            if res:
                return True;
            return False;

    @staticmethod
    def existe_sector(sector):
            """Indica si existe un sector por ID entero o nombre, sin distinguir mayúsculas."""
            if isinstance(sector, int):
                res = db.session.execute(select(Sector.id).where(Sector.id == sector)).first()
            else:
                res=db.session.execute(select(Sector).where(func.lower(Sector.nombre)==func.lower(str(sector)))).first();
            if res:
                return True;
            return False;


    def _verificar_sector_jefe(self, usuario_id, sector_id):
        """
        Restringe el sector al asignado al usuario si es jefe de servicio.

        Para otros usuarios, o si no se encuentra un usuario jefe, conserva el
        sector recibido.

        Args:
            usuario_id (int): Identificador del usuario autenticado.
            sector_id (int | None): Identificador del sector solicitado originalmente.

        Returns:
            int | None: ID del sector que se debe aplicar, o `None` si no hay filtro.
        """
        if usuario_id:
            usuario = servicio_roles.obtener_usuario_si_es_jefe(usuario_id)
            if usuario is not None:
                logger.info(f"Usuario {usuario_id} detectado como Jefe de Servicio. Sector filtrado forzado a ID: {usuario.sector_id}")
                return usuario.sector_id
        return sector_id

    def _configurar_agrupamiento(self, agrupar_por):
        """
        Devuelve la etiqueta de agrupación y la expresión para agrupar en SQL.

        Args:
            agrupar_por (str): `semana`, `mes`, `sector`, `tipo_comida`,
                `tipo_menu`, `tipo_solicitud` o `dia`. Los valores no reconocidos
                usan la fecha de retiro (`dia`).

        Returns:
            tuple: Par `(columna, criterio)`. `columna` lleva la etiqueta
                `agrupador`; `criterio` es la expresión usada en `GROUP BY`.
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
        elif agrupar_por == 'tipo_menu':
            criterio = func.coalesce(Menu.name, 'Sin menú')
            columna = criterio.label('agrupador')
        elif agrupar_por == 'tipo_solicitud':
            columna = case(
                (
                    or_(
                        func.lower(TipoPersonalHospital.nombre) == "residente",
                    ),
                    "Residentes",
                ),
                else_=TipoSolicitud.nombre,
            ).label('agrupador')
            criterio = columna
        else: # 'dia' o por defecto
            columna = Solicitud.fecha_para_retiro.label('agrupador')
            criterio = Solicitud.fecha_para_retiro
            
        return columna, criterio

    def _aplicar_filtros(self, query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu, estado=None):
        """
        Aplica los filtros opcionales a una consulta SQLAlchemy `Select`.

        Los límites de fecha son independientes e inclusivos. Las fechas de texto
        deben tener formato `AAAA-MM-DD`; los valores `datetime` se convierten a
        `date`. Comida y menú se filtran por sus IDs.

        Args:
            query: Consulta SQLAlchemy que incluye las entidades requeridas por
                los filtros.
            sector_id (int | None): ID de sector asociado al personal.
            fecha_desde (str | date | datetime | None): Límite inferior de retiro.
            fecha_hasta (str | date | datetime | None): Límite superior de retiro.
            tipo_comida (int | None): ID del tipo de comida.
            tipo_menu (int | None): ID del menú.

        Returns:
            sqlalchemy.sql.Select: La consulta con los filtros aplicados.
        """
        if sector_id:
            query = query.where(Solicitud.id_sector == sector_id)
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
        if estado:
            query = query.where(func.lower(Estado.nombre) == estado.casefold())
        return query

    @staticmethod
    def _condiciones_categoria():
        """Devuelve expresiones SQL para contar solicitudes regulares, excepcionales y de residentes."""
        es_residente = func.lower(TipoPersonalHospital.nombre) == "residente"
        tipo = func.lower(TipoSolicitud.nombre)
        es_regular = and_(not_(es_residente), tipo == "regular")
        es_excepcion = and_(not_(es_residente), tipo.in_(("excepcion", "excepción")))
        return es_regular, es_excepcion, es_residente

    @staticmethod
    def _aplicar_condicion_categoria(query, condicion):
        """Filtra por categoría (`regular`, `excepcion` o `residente`); `todas` no restringe."""
        valor = (condicion or "todas").strip().lower()
        regular, excepcion, residente = ResumenService._condiciones_categoria()
        condiciones = {
            "regular": regular, "regulares": regular,
            "excepcion": excepcion, "excepciones": excepcion,
            "residente": residente, "residentes": residente,
        }
        if valor in ("todas", "todos"):
            return query
        if valor not in condiciones:
            raise ValueError("La condición debe ser todas, regulares, excepciones o residentes.")
        return query.where(condiciones[valor])

    @staticmethod
    def _conteos_categoria():
        """Devuelve expresiones SQL que cuentan solicitudes por categoría."""
        regular, excepcion, residente = ResumenService._condiciones_categoria()
        return (
            func.count(case((regular, Solicitud.id))).label("regulares"),
            func.count(case((excepcion, Solicitud.id))).label("excepciones"),
            func.count(case((residente, Solicitud.id))).label("residentes"),
        )

    @staticmethod
    def _joins_resumen(query):
        """Agrega a la consulta los joins con personal y catálogos usados en resúmenes."""
        return (
            query.join(Personal, Solicitud.id_personal == Personal.id)
            .outerjoin(Sector, Solicitud.id_sector == Sector.id)
            .join(TipoDeComida, Solicitud.id_tipo_comida == TipoDeComida.id)
            .join(TipoSolicitud, Solicitud.id_tipo_solicitud == TipoSolicitud.id)
            .join(TipoPersonalHospital, Personal.id_tipo_personal == TipoPersonalHospital.id)
        )

    def obtener_resumen(self, fecha_desde, fecha_hasta, sector_id, tipo_comida, tipo_menu, agrupar_por, usuario_id, condicion, estado=None):
        """
        Cuenta las solicitudes activas agrupándolas por el criterio indicado.

        Si el usuario es jefe de servicio, su sector asignado reemplaza al filtro
        recibido. Los resultados se ordenan por total descendente.

        Args:
            fecha_desde (str | date | datetime | None): Fecha mínima inclusiva de retiro.
            fecha_hasta (str | date | datetime | None): Fecha máxima inclusiva de retiro.
            sector_id (int | None): ID de sector; puede ser reemplazado para un jefe.
            tipo_comida (int | None): ID del tipo de comida.
            tipo_menu (int | None): ID del menú.
            agrupar_por (str): Criterio aceptado por `_configurar_agrupamiento`.
            usuario_id (int | None): ID del usuario para aplicar la restricción de jefe.
            condicion (str | None): Categoría solicitada (`todas`, `regular`,
                `excepcion` o `residente`).

        Returns:
            list[dict]: Diccionarios con `agrupacion`, `regulares`, `excepciones`,
            `residentes` y `total`.
        """
        sector_id = self._verificar_sector_jefe(usuario_id, sector_id)
        columna_agrupador, criterio_group = self._configurar_agrupamiento(agrupar_por)
        columna_conteo = func.count(Solicitud.id).label('total')
        conteos_categoria = self._conteos_categoria()

        query = (
            select(columna_agrupador, *conteos_categoria, columna_conteo)
            .select_from(Solicitud)
            .join(Estado, Solicitud.id_estado == Estado.id)
            .where(Solicitud.borrado_logico.is_(False))
        )
        query = self._joins_resumen(query)
        if agrupar_por == 'tipo_menu':
            query = query.outerjoin(Menu, Solicitud.id_menu == Menu.id)
        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu, estado)
        query = self._aplicar_condicion_categoria(query, condicion)
        query = query.group_by(criterio_group).order_by(columna_conteo.desc())

        resultados = db.session.execute(query).all()
        logger.info(f"Resumen de solicitudes generado exitosamente agrupado por '{agrupar_por}'. Total registros: {len(resultados)}")
        return [self._fila_conteos(fila) for fila in resultados]

    def obtener_evolucion_por_agrupacion(self, fecha_desde, fecha_hasta, sector_id, tipo_comida,
                                         tipo_menu, periodo_por, agrupar_por, usuario_id, condicion, estado=None):
        """Cuenta solicitudes por período y por una dimensión del reporte.

        Args:
            fecha_desde, fecha_hasta: Límites inclusivos de la fecha de retiro.
            sector_id: Sector seleccionado; para jefes se fuerza su sector asignado.
            tipo_comida, tipo_menu: Filtros opcionales de catálogo.
            periodo_por: Período temporal: `dia`, `semana` o `mes`.
            agrupar_por: Dimensión de las series: `sector`, `tipo_comida`, `tipo_menu` o `tipo_solicitud`.
            usuario_id: Usuario que solicita el resumen.
            condicion: Categoría de solicitud seleccionada.

        Returns:
            list[dict]: Filas con `periodo`, `agrupacion` y `total`.
        """
        if periodo_por not in ('dia', 'semana', 'mes'):
            raise ValueError("La evolución debe agruparse por dia, semana o mes.")
        if agrupar_por not in ('sector', 'tipo_comida', 'tipo_menu', 'tipo_solicitud'):
            raise ValueError("La agrupación de la evolución no es válida.")

        sector_id = self._verificar_sector_jefe(usuario_id, sector_id)
        if periodo_por == 'semana':
            expresion_periodo = func.to_char(Solicitud.fecha_para_retiro, 'IYYY"-W"IW')
        elif periodo_por == 'mes':
            expresion_periodo = func.to_char(Solicitud.fecha_para_retiro, 'YYYY-MM')
        else:
            expresion_periodo = Solicitud.fecha_para_retiro
        columna_periodo = expresion_periodo.label('periodo')

        columna_agrupacion, criterio_agrupacion = self._configurar_agrupamiento(agrupar_por)
        if agrupar_por == 'sector':
            expresion_agrupacion = func.coalesce(Sector.nombre, 'Sin sector')
            columna_agrupacion = expresion_agrupacion.label('agrupador')
            criterio_agrupacion = expresion_agrupacion
        total = func.count(Solicitud.id).label('total')
        query = (
            select(columna_periodo, columna_agrupacion, total)
            .select_from(Solicitud)
            .join(Estado, Solicitud.id_estado == Estado.id)
            .where(Solicitud.borrado_logico.is_(False))
        )
        query = self._joins_resumen(query)
        if agrupar_por == 'tipo_menu':
            query = query.join(Menu, Solicitud.id_menu == Menu.id)
        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu, estado)
        query = self._aplicar_condicion_categoria(query, condicion)
        query = query.group_by(expresion_periodo, criterio_agrupacion).order_by(expresion_periodo, criterio_agrupacion)

        resultados = db.session.execute(query).all()
        logger.info(
            "Evolución de solicitudes por período '%s' y agrupación '%s'. Filas: %s",
            periodo_por, agrupar_por, len(resultados),
        )
        return [
            {
                'periodo': str(fila.periodo),
                'agrupacion': str(fila.agrupador),
                'total': int(fila.total or 0),
            }
            for fila in resultados
        ]

    @staticmethod
    def _fila_conteos(fila):
        """Convierte una fila agregada de SQLAlchemy al formato común de resumen."""
        return {
            "agrupacion": str(fila.agrupador),
            "regulares": fila.regulares or 0,
            "excepciones": fila.excepciones or 0,
            "residentes": fila.residentes or 0,
            "total": (
                fila.total if hasattr(fila, "total")
                else fila.comidas if hasattr(fila, "comidas")
                else fila.autorizados or 0
            ),
        }

    def obtener_resumen_autorizaciones(self, fecha_desde, fecha_hasta, sector_id, tipo_comida, tipo_menu, agrupar_por, condicion, estado=None):
        """
        Cuenta solicitudes activas y autorizadas, agrupándolas por el criterio indicado.

        La diferencia se calcula como solicitudes totales menos autorizadas. No
        aplica la restricción de sector por rol que usa `obtener_resumen`.

        Args:
            fecha_desde (str | date | datetime | None): Fecha mínima inclusiva de retiro.
            fecha_hasta (str | date | datetime | None): Fecha máxima inclusiva de retiro.
            sector_id (int | None): ID de sector.
            tipo_comida (int | None): ID del tipo de comida.
            tipo_menu (int | None): ID del menú.
            agrupar_por (str): Criterio aceptado por `_configurar_agrupamiento`.
            condicion (str | None): Categoría a incluir; `todas` 


        Returns:
            list[dict]: Cada diccionario contiene los campos comunes de conteo,
            `total_solicitudes`, `total_autorizadas` y `diferencia`.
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
        if agrupar_por == 'tipo_menu':
            query = query.join(Menu, Solicitud.id_menu == Menu.id)
        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu, estado)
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
        
    
    def obtener_resumen_entregas(self, fecha_desde, fecha_hasta, sector_id, tipo_comida, tipo_menu, agrupar_por, condicion, estado=None):
        """
        Cuenta solicitudes autorizadas y entregas activas, agrupándolas por el criterio indicado.

        La diferencia es el total autorizado menos las entregas asociadas que no
        están borradas lógicamente. No aplica la restricción de sector por rol.

        Args:
            fecha_desde (str | date | datetime | None): Fecha mínima inclusiva de retiro.
            fecha_hasta (str | date | datetime | None): Fecha máxima inclusiva de retiro.
            sector_id (int | None): ID de sector.
            tipo_comida (int | None): ID del tipo de comida.
            tipo_menu (int | None): ID del menú.
            agrupar_por (str): Criterio aceptado por `_configurar_agrupamiento`.
            condicion (str | None): Categoría a incluir; `todas` 

        Returns:
            list[dict]: Cada diccionario contiene los campos comunes de conteo,
            `total_autorizadas`, `total_entregadas` y `diferencia`.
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
        if agrupar_por == 'tipo_menu':
            query = query.join(Menu, Solicitud.id_menu == Menu.id)
        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu, estado)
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

