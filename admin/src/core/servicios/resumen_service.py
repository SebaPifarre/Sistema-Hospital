from sqlalchemy import select, func, and_, case
from src.core.database import db
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from src.core.servicios.servicio_roles import servicio_roles
from src.core.modelos.servicios_related.estados import Estado
from datetime import datetime, date

class ResumenService:
    
    def _verificar_sector_jefe(self, usuario_id, sector_id):
        if usuario_id:
            usuario = servicio_roles.obtener_usuario_si_es_jefe(usuario_id)
            if usuario is not None:
                return usuario.sector_id
        return sector_id

    def _configurar_agrupamiento(self, agrupar_por):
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
        else: # 'dia' o por defecto
            columna = Solicitud.fecha_para_retiro.label('agrupador')
            criterio = Solicitud.fecha_para_retiro
            
        return columna, criterio

    def _aplicar_filtros(self, query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu):
    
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
        query = query.where(func.lower(TipoDeComida.tipo) == tipo_comida)
     if tipo_menu:
        query = query.where(Solicitud.id_menu == tipo_menu)
     return query

    def obtener_resumen(self, fecha_desde, fecha_hasta, sector_id, tipo_comida, tipo_menu, agrupar_por, usuario_id):
        sector_id = self._verificar_sector_jefe(usuario_id, sector_id)
        columna_agrupador, criterio_group = self._configurar_agrupamiento(agrupar_por)
        columna_conteo = func.count(Solicitud.id).label('total')

        query = (
            select(columna_agrupador, columna_conteo)
            .join(Personal, Solicitud.id_personal == Personal.id)
            .join(Sector, Personal.sector_id == Sector.id)
            .join(TipoDeComida, Solicitud.id_tipo_comida == TipoDeComida.id)
        )

        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu)
        query = query.group_by(criterio_group).order_by(columna_conteo.desc())

        resultados = db.session.execute(query).all()

        return [
            {
                "agrupacion": str(fila.agrupador),
                "total": fila.total
            }
            for fila in resultados
        ]

    def obtener_resumen_autorizaciones(self, fecha_desde, fecha_hasta, sector_id, tipo_comida, tipo_menu, agrupar_por, usuario_id=None):
        sector_id = self._verificar_sector_jefe(usuario_id, sector_id)
        columna_agrupador, criterio_group = self._configurar_agrupamiento(agrupar_por)

        total_solicitudes = func.count(Solicitud.id).label('comidas')
        total_autorizadas = func.count(
            case((Estado.nombre == 'autorizado', Solicitud.id), else_=None)
        ).label('autorizados')

        query = (
            select(columna_agrupador, total_solicitudes, total_autorizadas)
            .join(Personal, Solicitud.id_personal == Personal.id)
            .join(Sector, Personal.sector_id == Sector.id)
            .join(TipoDeComida, Solicitud.id_tipo_comida == TipoDeComida.id)
            .join(Estado, Solicitud.id_estado == Estado.id) 
        )

        query = self._aplicar_filtros(query, sector_id, fecha_desde, fecha_hasta, tipo_comida, tipo_menu)
        query = query.group_by(criterio_group).order_by(criterio_group)

        resultados = db.session.execute(query).all()

        resumen_final = []
        for fila in resultados:
            comidas = fila.comidas or 0
            autorizados = fila.autorizados or 0
            diferencia = comidas - autorizados 

            resumen_final.append({
                "agrupacion": str(fila.agrupador),
                "total_solicitudes": comidas,
                "total_autorizadas": autorizados,
                "diferencia": diferencia
            })

        return resumen_final