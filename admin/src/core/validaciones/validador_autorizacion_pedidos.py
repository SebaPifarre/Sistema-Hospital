def validar_autorizacion(datos):
    """
        Valida el formato de los datos enviados para autorizar un pedido.

        Args:
            datos (dict): Cuerpo JSON de la solicitud.

        Returns:
            list: Lista de solicitudes con sus decisiones de autorización.

        Raises:
            ValueError: Si los datos tienen un formato inválido.
    """

    if not isinstance(datos, dict):
        raise ValueError("El cuerpo de la petición debe ser un objeto JSON.")
    
    solicitudes = datos.get("solicitudes")

    if not isinstance(solicitudes, list) or not solicitudes:
        raise ValueError("Debe proporcionar una lista no vacía de solicitudes.")
    
    # Verificar que al menos una solicitud sea autorizada.
    if not any(solicitud["autorizada"] for solicitud in solicitudes):
        raise ValueError(
            "Debe autorizar al menos una solicitud para aprobar el pedido."
        )

    ids_recibidos = set()

    for solicitud in solicitudes:
        if not isinstance(solicitud, dict):
            raise ValueError("El formato de las solicitudes es inválido.")
        
        solicitud_id = solicitud.get("solicitud_id")
        autorizada = solicitud.get("autorizada")

        if type(solicitud_id) is not int or solicitud_id < 0:
            raise ValueError("El id de una solicitud no es válido.")
        
        if solicitud_id in ids_recibidos:
            raise ValueError( f"La solicitud {solicitud_id} está duplicada.")
        

        ids_recibidos.add(solicitud_id)

    return solicitudes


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
        return None

    if not isinstance(datos, dict):
        raise ValueError("El cuerpo debe ser un objeto JSON.")
    
    motivo = datos.get("motivo_rechazo")

    if motivo is None: 
        return None
    
    if not isinstance(motivo, str):
        raise ValueError("El motivo del rechazo debe ser un texto.")
    
    motivo = motivo.strip()

    if len(motivo) > 500:
        raise ValueError("El motivo del rechazo no puede superar los 500 caracteres.")
    
    return motivo if motivo else None