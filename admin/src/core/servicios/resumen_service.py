from sqlalchemy import select, func, and_, case
from src.core.database import db
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from src.core.servicios.servicio_roles import servicio_roles
from src.core.modelos.servicios_related.estados import Estado

class ResumenService:
    
    def obtener_resumen(self, fecha_desde, fecha_hasta, sector_id, tipo_comida, tipo_menu, agrupar_por, usuario_id):
        columna_conteo = func.count(Solicitud.id).label('total')
        #se fija si el usuario es jefe de servicio
        usuario=servicio_roles.obtener_usuario_si_es_jefe(usuario_id)
        if usuario != None:
                sector_id = usuario.sector_id  
        #Configura la columna de agrupamiento
        if agrupar_por == 'dia':
            columna_agrupador = Solicitud.fecha_para_retiro.label('agrupador')
            criterio_group = Solicitud.fecha_para_retiro

        elif agrupar_por == 'semana':
            # Extrae el año y la semana
            columna_agrupador = func.to_char(Solicitud.fecha_para_retiro, 'IYYY"-W"IW').label('agrupador')
            criterio_group = columna_agrupador

        elif agrupar_por == 'mes':
            # Extrae el año y el mes
            columna_agrupador = func.to_char(Solicitud.fecha_para_retiro, 'YYYY-MM').label('agrupador')
            criterio_group = columna_agrupador

        elif agrupar_por == 'sector':
            columna_agrupador = Sector.nombre.label('agrupador')
            criterio_group = Sector.nombre

        elif agrupar_por == 'tipo_comida':
            columna_agrupador = TipoDeComida.tipo.label('agrupador')
            criterio_group = TipoDeComida.tipo
            

        query = select(columna_agrupador, columna_conteo).join(Personal, Solicitud.id_personal == Personal.id).join(Sector, Personal.sector_id == Sector.id).join(TipoDeComida, Solicitud.id_tipo_comida == TipoDeComida.id)

        if sector_id:
            query = query.where(Personal.sector_id == sector_id)

        if fecha_desde:
            query = query.where(Solicitud.fecha_para_retiro >= fecha_desde)
            
        if fecha_hasta:
            query = query.where(Solicitud.fecha_para_retiro <= fecha_hasta)

        if tipo_comida:
            query = query.where(TipoDeComida.tipo == tipo_comida)

        if tipo_menu:
            query = query.where(Solicitud.id_menu == tipo_menu)

        query = query.group_by(criterio_group).order_by(columna_conteo.desc())

        resultados = db.session.execute(query).all()

        return [
            {
                "agrupacion": str(fila.agrupador),
                "total": fila.total
            }
            for fila in resultados
        ]

    def obtener_resumen_autorizaciones(self, fecha_desde, fecha_hasta, sector_id, tipo_comida, tipo_menu, agrupar_por):
        
        if agrupar_por == 'dia':
            columna_agrupador = Solicitud.fecha_para_retiro.label('agrupador')
            criterio_group = Solicitud.fecha_para_retiro
        elif agrupar_por == 'mes':
            columna_agrupador = func.to_char(Solicitud.fecha_para_retiro, 'YYYY-MM').label('agrupador')
            criterio_group = columna_agrupador
        elif agrupar_por == 'sector':
            columna_agrupador = Sector.nombre.label('agrupador')
            criterio_group = Sector.nombre
        elif agrupar_por == 'tipo_comida':
            columna_agrupador = TipoDeComida.tipo.label('agrupador')
            criterio_group = TipoDeComida.tipo
        else:
            columna_agrupador = Solicitud.fecha_para_retiro.label('agrupador')
            criterio_group = Solicitud.fecha_para_retiro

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

        if sector_id:
            query = query.where(Personal.sector_id == sector_id)
        if fecha_desde:
            query = query.where(Solicitud.fecha_para_retiro >= fecha_desde)
        if fecha_hasta:
            query = query.where(Solicitud.fecha_para_retiro <= fecha_hasta)
        if tipo_comida:
            query = query.where(TipoDeComida.tipo == tipo_comida)
        if tipo_menu:
            query = query.where(Solicitud.id_menu == tipo_menu)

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