from datetime import date, datetime, timedelta

from sqlalchemy import select

from src.core.modelos.servicios_related.pedido import Pedido
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.personal_hospital_related.personales import Personal


'''Consultas compartidas entre los pedidos de los Jefes de Servicio y la
generación de almuerzos de residentes.

Un residente puede recibir comida de cualquier sector, pero como máximo una
comida de cada tipo por día entre todos los sectores. Ambos flujos usan estas
funciones para respetar esa regla con la misma definición de "ya asignada".
'''


def _a_fecha(valor) -> date:
    """Normaliza a date un valor que la base devuelve como datetime (fecha_para_retiro es DateTime)."""
    return valor.date() if isinstance(valor, datetime) else valor


def bloquear_personal(session, ids_personal) -> None:
    """
    Bloquea las filas de las personas durante la transacción.

    Lo usan los dos flujos que asignan comidas a residentes: como cada uno
    bloquea un sector distinto, sin esto podrían asignarle a la misma persona
    la misma comida al mismo tiempo. Se bloquea en orden de id para que dos
    transacciones no se esperen mutuamente (deadlock).
    """

    if not ids_personal:
        return

    session.execute(
        select(Personal.id)
        .where(Personal.id.in_(ids_personal))
        .order_by(Personal.id)
        .with_for_update()
    ).all()


def comidas_asignadas(session, ids_personal, inicio: date, fin: date, ids_tipo_comida,
                      id_rechazado: int, sector_id_excluir=None) -> list[tuple]:
    """
    Obtiene las comidas vigentes de las personas en un rango de fechas.

    Cuentan las confirmadas y autorizadas; las rechazadas y borradas no.

    Args:
        ids_personal: IDs de las personas a consultar.
        inicio, fin (date): Rango de fechas, ambos inclusive.
        ids_tipo_comida: IDs de los tipos de comida a consultar.
        id_rechazado (int): ID del estado rechazado.
        sector_id_excluir (int, optional): No contar las comidas de este sector.

    Returns:
        list[tuple]: (id_personal, fecha, id_tipo_comida, Sector) por cada comida.
    """

    if not ids_personal or not ids_tipo_comida:
        return []

    consulta = (
        select(Solicitud.id_personal, Solicitud.fecha_para_retiro, Solicitud.id_tipo_comida, Sector)
        .join(Pedido, Solicitud.id_pedido == Pedido.id)
        .join(Sector, Solicitud.id_sector == Sector.id)
        .where(
            Solicitud.id_personal.in_(ids_personal),
            Solicitud.id_tipo_comida.in_(ids_tipo_comida),
            # Se compara contra el día siguiente por si alguna fecha guardada tiene hora.
            Solicitud.fecha_para_retiro >= inicio,
            Solicitud.fecha_para_retiro < fin + timedelta(days=1),
            Solicitud.id_estado != id_rechazado,
            Solicitud.borrado_logico.is_(False),
            Pedido.borrado_logico.is_(False),
        )
    )

    if sector_id_excluir is not None:
        consulta = consulta.where(Solicitud.id_sector != sector_id_excluir)

    return [
        (id_personal, _a_fecha(fecha), id_tipo_comida, sector)
        for id_personal, fecha, id_tipo_comida, sector in session.execute(consulta)
    ]
