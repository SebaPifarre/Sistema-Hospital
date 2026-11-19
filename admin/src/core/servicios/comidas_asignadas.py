from datetime import date, datetime, timedelta

from sqlalchemy import select

from src.core.modelos.servicios_related.pedido import Pedido
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.sector_related.sector import Sector


'''Consulta compartida entre los pedidos de los Jefes de Servicio y la
generación de almuerzos de residentes.

Una persona tiene como máximo una solicitud de cada tipo de comida por día,
entre todos los sectores. Lo garantiza el índice único de solicitudes
(persona, fecha, tipo de comida), que cuenta todas las solicitudes no
borradas, incluidas las rechazadas. Esta consulta usa el mismo criterio, para
poder avisar con un mensaje claro antes de que la base rechace el INSERT.
'''


def _a_fecha(valor) -> date:
    """Normaliza a date un valor que la base devuelve como datetime (fecha_para_retiro es DateTime)."""
    return valor.date() if isinstance(valor, datetime) else valor


def comidas_asignadas(session, ids_personal, inicio: date, fin: date, ids_tipo_comida,
                      id_rechazado: int, sector_id_excluir=None) -> list[tuple]:
    """
    Obtiene las comidas de las personas en un rango de fechas.

    Cuentan todas las solicitudes no borradas, también las rechazadas.

    Args:
        ids_personal: IDs de las personas a consultar.
        inicio, fin (date): Rango de fechas, ambos inclusive.
        ids_tipo_comida: IDs de los tipos de comida a consultar.
        id_rechazado (int): ID del estado rechazado, para marcar las rechazadas.
        sector_id_excluir (int, optional): No contar las comidas de este sector.

    Returns:
        list[tuple]: (id_personal, fecha, id_tipo_comida, Sector, rechazada) por cada comida.
    """

    if not ids_personal or not ids_tipo_comida:
        return []

    consulta = (
        select(Solicitud.id_personal, Solicitud.fecha_para_retiro, Solicitud.id_tipo_comida,
               Sector, Solicitud.id_estado)
        .join(Pedido, Solicitud.id_pedido == Pedido.id)
        .join(Sector, Solicitud.id_sector == Sector.id)
        .where(
            Solicitud.id_personal.in_(ids_personal),
            Solicitud.id_tipo_comida.in_(ids_tipo_comida),
            # Se compara contra el día siguiente por si alguna fecha guardada tiene hora.
            Solicitud.fecha_para_retiro >= inicio,
            Solicitud.fecha_para_retiro < fin + timedelta(days=1),
            Solicitud.borrado_logico.is_(False),
        )
    )

    if sector_id_excluir is not None:
        consulta = consulta.where(Solicitud.id_sector != sector_id_excluir)

    return [
        (id_personal, _a_fecha(fecha), id_tipo_comida, sector, id_estado == id_rechazado)
        for id_personal, fecha, id_tipo_comida, sector, id_estado in session.execute(consulta)
    ]
