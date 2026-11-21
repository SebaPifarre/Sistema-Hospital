from datetime import date, datetime
from src.core.utils.hora_local import hoy_local

from werkzeug.exceptions import Conflict, BadRequest

def validar_autorizacion(datos):
    """
    Valida el formato de las solicitudes recibidas para autorizar un pedido.

    Comprueba que los identificadores sean enteros positivos,
    que no existan solicitudes duplicadas y que cada decisión
    sea un booleano. Exige que al menos una solicitud sea autorizada.

    Args:
        datos (dict): Cuerpo JSON de la petición.

    Returns:
        list: Solicitudes validadas con sus decisiones de autorización.

    Raises:
        ValueError: Si los datos tienen un formato inválido.
    """

    if not isinstance(datos, dict):
        raise ValueError("El cuerpo de la petición debe ser un objeto JSON.")
    
    solicitudes = datos.get("solicitudes")

    if not isinstance(solicitudes, list) or not solicitudes:
        raise ValueError("Debe proporcionar una lista no vacía de solicitudes.")
    

    ids_recibidos = set()

    for solicitud in solicitudes:

        # Primero valido que cada elemento sea un diccionario.
        if not isinstance(solicitud, dict):
            raise ValueError("El formato de las solicitudes es inválido.")

        solicitud_id = solicitud.get("solicitud_id")
        autorizada = solicitud.get("autorizada")

        # Valido el identificador.
        if type(solicitud_id) is not int or solicitud_id <= 0:
            raise ValueError("El id de una solicitud no es válido.")

        # Valido que la decisión sea un booleano.
        if type(autorizada) is not bool:
            raise ValueError(
                f"La decisión de autorización de la solicitud {solicitud_id} debe ser un booleano."
            )

        # Verifico que el ID no se repita.
        if solicitud_id in ids_recibidos:
            raise ValueError(f"La solicitud {solicitud_id} está duplicada.")

        ids_recibidos.add(solicitud_id)

    ultima = datos.get("ultima_modificacion")
    try:
        ultima = datetime.fromisoformat(ultima)
    except (TypeError, ValueError):
        raise ValueError("Debe enviar 'ultima_modificacion' tal como la devuelve el detalle del pedido.")

    if ultima.tzinfo is None:
        raise ValueError("'ultima_modificacion' debe incluir la zona horaria.")

    return solicitudes, ultima


def validar_rechazo(datos):
    """
        Valida el motivo de rechazo de un pedido.

        Args:
            datos (dict | None): Datos recibidos en el cuerpo JSON.

        Returns:
            str | None: Motivo de rechazo o None si no se proporcionó.

        Raises:
            ValueError: Si el motivo tiene un formato inválido.
    """

    if datos is None: 
        raise ValueError("Se requiere un cuerpo JSON para el motivo de rechazo.")

    if not isinstance(datos, dict):
        raise ValueError("El cuerpo debe ser un objeto JSON.")
    
    motivo = datos.get("motivo_rechazo")

    if motivo is None: 
        raise ValueError("Se requiere un motivo de rechazo para rechazar el pedido.")
    
    if not isinstance(motivo, str):
        raise ValueError("El motivo del rechazo debe ser un texto.")


    motivo = motivo.strip()

    if motivo == "":
        raise ValueError("El motivo de rechazo no puede estar vacío.")

    if not isinstance(motivo, str):
        raise ValueError("El motivo del rechazo debe ser un texto.")
    
    motivo = motivo.strip()

    if len(motivo) > 500:
        raise ValueError("El motivo del rechazo no puede superar los 500 caracteres.")
    
    return motivo 

def motivo_bloqueo(pedido) -> str | None:
    """Devuelve por qué el pedido no puede autorizarse ni corregirse, o None si se puede."""
    if pedido.fecha_inicio.date() < hoy_local():
        return "No se pueden autorizar pedidos de días anteriores."
    if pedido.estado.nombre.casefold() == "rechazado":
        return "El pedido fue rechazado y no puede autorizarse."
    if any(s.id_entrega is not None for s in pedido.solicitudes):
        return "El pedido ya tiene comidas entregadas y no puede editarse."
    return None


def validar_pedido_modificable(pedido, ultima_modificacion):
    """Lanza 409 si el pedido no se puede tocar o si cambió desde que se abrió.

    Llamarla desde el servicio, con el pedido ya bloqueado (with_for_update).
    """
    motivo = motivo_bloqueo(pedido)
    if motivo:
        raise Conflict(motivo)
    if pedido.updated_at != ultima_modificacion:
        raise Conflict("El pedido cambió mientras lo revisabas. Recargalo para ver la versión actual.")

def validar_rango_fechas(inicio, fin):
    """
        Valida que el rango de fechas tenga inicio y fin, y que el inicio no sea posterior al fin.

        Args:
            inicio (date | None): Primera fecha del rango.
            fin (date | None): Última fecha del rango.

        Raises:
            BadRequest: Si falta alguna de las dos fechas o el inicio es posterior al fin.
    """
    if inicio is None or fin is None:
        raise BadRequest("Se deben proporcionar fechas de inicio y fin")
    if inicio > fin:
        raise BadRequest("El inicio debe ser anterior al fin")

def validar_estado_pedido(estado):
    """
        Valida que el estado sea uno de los estados de un pedido.

        Args:
            estado (str | None): Estado recibido; None si no vino.

        Raises:
            BadRequest: Si vino un estado que no es confirmado, autorizado ni rechazado.
    """
    estados_posibles = ("autorizado", "confirmado", "rechazado")
    if (estado is not None and estado.casefold() not in estados_posibles):
        raise BadRequest("El estado tiene que ser confirmado, autorizado o rechazado")