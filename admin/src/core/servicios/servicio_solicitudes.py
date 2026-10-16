from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.database import db
from sqlalchemy import exists, select, update, func, or_

FILTROS_PERMITIDOS = {
    'id_personal': lambda v: Solicitud.id_personal == v,
    'fecha': lambda v: Solicitud.fecha_para_retiro == v,
    'id_tipo_comida': lambda v: Solicitud.id_tipo_comida == v,
    'id_menu': lambda v: Solicitud.id_menu == v,  
    'id_sector': lambda v: Solicitud.id_sector == v, 
    }

class ServicioSolicitud:
    def obtener_solicitud_filtrada(id_personal:int, filtros)->Solicitud:
        filtros['id_personal'] = id_personal
        condiciones = [FILTROS_PERMITIDOS[campo](valor) for campo, valor in filtros.items()
                            if valor is not None and campo in FILTROS_PERMITIDOS]
        return db.session.scalars(
            select(Solicitud).where(**condiciones)
        ).first()

    def obtener_solicitudes_filtradas(id_personal:int, filtros)->Solicitud:
            filtros['id_personal'] = id_personal
            condiciones = [FILTROS_PERMITIDOS[campo](valor) for campo, valor in filtros.items()
                                if valor is not None and campo in FILTROS_PERMITIDOS]
            return db.session.scalars(
                select(Solicitud).where(**condiciones)
            ).all()
                