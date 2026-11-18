from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.database import db
from sqlalchemy import exists, select, update, func, or_, Date, cast


# cambio: ya no filtro por id_menu ni id_sector ya que no corresponden a la entrega
FILTROS_PERMITIDOS = {
    'id_personal': lambda v: Solicitud.id_personal == v,
    'fecha': lambda v:  cast(Solicitud.fecha_para_retiro, Date) == v,
    'id_tipo_comida': lambda v: Solicitud.id_tipo_comida == v,
    # 'id_menu': lambda v: Solicitud.id_menu == v,  
    # 'id_sector': lambda v: Solicitud.id_sector == v, 
    }

class ServicioSolicitud:
    def obtener_solicitud_filtrada(id_personal:int, filtross)->Solicitud:
        filtros = {**filtross, 'id_personal': id_personal}
        condiciones = [FILTROS_PERMITIDOS[campo](valor) for campo, valor in filtros.items()
                            if valor is not None and campo in FILTROS_PERMITIDOS]
        return db.session.scalars(
            select(Solicitud).where(Solicitud.borrado_logico == False, *condiciones)
        ).first()

    def obtener_solicitudes_filtradas(id_personal:int, filtross)->Solicitud:
            filtros = {**filtross, 'id_personal': id_personal}
            condiciones = [FILTROS_PERMITIDOS[campo](valor) for campo, valor in filtros.items()
                                if valor is not None and campo in FILTROS_PERMITIDOS]
            return db.session.scalars(
                select(Solicitud).where(Solicitud.borrado_logico == False, *condiciones)
            ).all()
                