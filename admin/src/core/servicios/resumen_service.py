from sqlalchemy import select, func, and_, case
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
from datetime import datetime, date
import logging

logger = logger = logging.getLogger(__name__)


class ResumenService:
    """
    Servicio encargado de generar resúmenes estadísticos e informes 
    de solicitudes y autorizaciones de comidas, aplicando filtros y 
    restricciones de seguridad por rol.
    """
    def existe_comida(tipo_comida):
        res=db.session.execute(select(TipoDeComida).where(func.lower(TipoDeComida.tipo)==func.lower(tipo_comida))).first();
        if res:
            return True;
        return False;

    def existe_menu(tipo_menu):
            res=db.session.execute(select(Menu).where(func.lower(Menu.name)==func.lower(tipo_menu))).first();
            if res:
                return True;
            return False;

    def existe_sector(sector):
            res=db.session.execute(select(Sector).where(func.lower(Sector.nombre)==func.lower(sector))).first();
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

    def _aplicar_filtros(self, query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu, condicion):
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
     if condicion and condicion.lower() != "todos":
         query = query.where(func.lower(TipoSolicitud.nombre) == func.lower(condicion))
     return query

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

        total_regulares= func.count(case((func.lower(TipoSolicitud.nombre) == 'regular', Solicitud.id,func.lower(TipoPersonalHospital) != 'residente' ))).label("regulares")
        total_excepciones= func.count(case((func.lower(TipoSolicitud.nombre) == 'excepcion', Solicitud.id,func.lower(TipoPersonalHospital) != 'residente'))).label("excepciones")
        total_residentes= func.count(case((func.lower(TipoPersonalHospital.nombre)== 'residente', Solicitud.id))).label("residentes")

        query = (
            select(columna_agrupador,total_regulares, total_excepciones, total_residentes, columna_conteo)
            .join(Personal, Solicitud.id_personal == Personal.id)
            .join(Sector, Personal.sector_id == Sector.id)
            .join(TipoDeComida, Solicitud.id_tipo_comida == TipoDeComida.id).join(TipoPersonalHospital, Personal.id_tipo_personal == TipoPersonalHospital.id).where( Solicitud.borrado_logico == False)
        )

        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu, condicion)
        query = query.group_by(criterio_group).order_by(columna_conteo.desc())

        resultados = db.session.execute(query).all()
        logger.info(f"Resumen de solicitudes generado exitosamente agrupado por '{agrupar_por}'. Total registros: {len(resultados)}")
        if (func.lower(condicion) == "todas"):
            return [
                {
                    "agrupacion": str(fila.agrupador),
                    "regulares": fila.regulares or 0,
                    "excepciones": fila.excepciones or 0,
                    "residentes": fila.residentes or 0,
                    "total": fila.total
             }
                for fila in resultados
            ]
        if (func.lower(condicion) == "excepciones"):
            return [
             {
              "agrupacion": str(fila.agrupador),
               "excepciones": fila.excepciones or 0,
               "total": fila.total
             }
            for fila in resultados
            ]
        if (func.lower(condicion) == "regulares"):
         return [
         {
           "agrupacion": str(fila.agrupador),
           "regulares": fila.regulares or 0,
           "total": fila.total
             }
           for fila in resultados
         ]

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
            case((Estado.nombre == 'autorizado', Solicitud.id), else_=None)
        ).label('autorizados')

        total_regulares= func.count(case((func.lower(TipoSolicitud.nombre) == 'regular', Solicitud.id,func.lower(TipoPersonalHospital) != 'residente' ))).label("regulares")
        total_excepciones= func.count(case((func.lower(TipoSolicitud.nombre) == 'excepcion', Solicitud.id,func.lower(TipoPersonalHospital) != 'residente'))).label("excepciones")
        total_residentes= func.count(case((func.lower(TipoPersonalHospital.nombre)== 'residente', Solicitud.id))).label("residentes")

        query = (
            select(columna_agrupador,total_regulares,total_excepciones,total_residentes, total_solicitudes, total_autorizadas)
            .join(Personal, Solicitud.id_personal == Personal.id)
            .join(Sector, Personal.sector_id == Sector.id)
            .join(TipoDeComida, Solicitud.id_tipo_comida == TipoDeComida.id)
            .join(Estado, Solicitud.id_estado == Estado.id).join(TipoSolicitud, Solicitud.id_tipo_solicitud == TipoSolicitud.id).where( Solicitud.borrado_logico == False)
        )

        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu,condicion)
        query = query.group_by(criterio_group).order_by(criterio_group)

        resultados = db.session.execute(query).all()
        logger.info(f"Resumen de autorizaciones generado exitosamente agrupado por '{agrupar_por}'. Total registros: {len(resultados)}")
        resumen_final = []
        if func(condicion).lower() == "todas":
            for fila in resultados:
                comidas = fila.comidas or 0
                autorizados = fila.autorizados or 0
                diferencia = comidas - autorizados
                regulares = fila.regulares or 0
                excepciones = fila.excepciones or 0
                residentes = fila.residentes or 0

                resumen_final.append({
                 "agrupacion": str(fila.agrupador),
                 "regulares": regulares,
                 "excepcion" : excepciones,
                 "residentes": residentes,
                 "total_solicitudes": comidas,
                 "total_autorizadas": autorizados,
                 "diferencia": diferencia
                })

            return resumen_final
        if func(condicion).lower() == "regulares":
                    for fila in resultados:
                        comidas = fila.comidas or 0
                        autorizados = fila.autorizados or 0
                        diferencia = comidas - autorizados
                        regulares = fila.regulares or 0
                        residentes = fila.residentes or 0
        
                        resumen_final.append({
                         "agrupacion": str(fila.agrupador),
                         "regulares": regulares,
                         "total_autorizadas": autorizados,
                         "diferencia": diferencia
                        })
        
                    return resumen_final
        if func(condicion).lower() == "excepciones":
                    for fila in resultados:
                        comidas = fila.comidas or 0
                        autorizados = fila.autorizados or 0
                        diferencia = comidas - autorizados 
                        regulares = fila.regulares or 0
                        excepciones = fila.excepciones or 0
                        residentes = fila.residentes or 0
        
                        resumen_final.append({
                         "agrupacion": str(fila.agrupador),
                         "excepcion" : excepciones,
                         "total_autorizadas": autorizados,
                         "diferencia": diferencia
                        })
        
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
        total_regulares= func.count(case((func.lower(TipoSolicitud.nombre) == 'regular', Solicitud.id,func.lower(TipoPersonalHospital) != 'residente' ))).label("regulares")
        total_excepciones= func.count(case((func.lower(TipoSolicitud.nombre) == 'excepcion', Solicitud.id,func.lower(TipoPersonalHospital) != 'residente'))).label("excepciones")
        total_residentes= func.count(case((func.lower(TipoPersonalHospital.nombre)== 'residente', Solicitud.id))).label("residentes")
        query = (
            select(columna_agrupador,total_regulares,total_excepciones, total_residentes, total_autorizadas, total_entregadas)
            .join(Personal, Solicitud.id_personal == Personal.id)
            .join(Sector, Personal.sector_id == Sector.id)
            .join(TipoDeComida, Solicitud.id_tipo_comida == TipoDeComida.id)
            .join(Estado, Solicitud.id_estado == Estado.id)
            .outerjoin(Entrega, Solicitud.id_entrega == Entrega.id)  # Outerjoin para no perder solicitudes sin entregar
            .where(Solicitud.borrado_logico == False, func.lower(Estado.nombre) == 'autorizado')
        )

        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu, condicion)
        query = query.group_by(criterio_group).order_by(criterio_group)

        resultados = db.session.execute(query).all()
        logger.info(f"Resumen de entregas generado exitosamente agrupado por '{agrupar_por}'. Total registros: {len(resultados)}")
        resumen_final = []
        if func(condicion).lower() == "todas":
            for fila in resultados:
                regulares: fila.regulares or 0
                excepciones: fila.excepciones or 0
                residentes: fila.residentes or 0
                autorizados = fila.autorizados or 0
                entregados = fila.entregados or 0
                diferencia = autorizados - entregados  # Autorizados vs Entregados

                resumen_final.append({
                    "agrupacion": str(fila.agrupador),
                    "regulares": regulares,
                    "excepciones": excepciones,
                    "residentes": residentes,
                    "total_autorizadas": autorizados,
                    "total_entregadas": entregados,
                    "diferencia": diferencia
                })

            return resumen_final
        if func(condicion).lower() == "regulares":
            for fila in resultados:
                regulares: fila.regulares or 0
                entregados: fila.entregados or 0
                diferencia: residentes-entregados

                resumen_final.append({
                    "agrupacion": str(fila.agrupacion),
                    "regulares": regulares,
                    diferencia: diferencia
                })
            return resumen_final
        if func(condicion).lower() == "excepciones":
            for fila in resultados:
              excepciones: fila.excepciones or 0
              entregados: fila.entregados or 0
              diferencia: excepciones-entregados
            
              resumen_final.append({
                  "agrupacion": str(fila.agrupacion),
                  "regulares": excepciones,
                   diferencia: diferencia
                  })
            return resumen_final

