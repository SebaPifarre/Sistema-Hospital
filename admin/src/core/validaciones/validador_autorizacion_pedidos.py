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
    hay_autorizada = False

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

        # Registro si al menos una solicitud fue autorizada.
        if autorizada:
            hay_autorizada = True

    if not hay_autorizada:
        raise ValueError(
            "Debe autorizar al menos una solicitud para aprobar el pedido."
        )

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