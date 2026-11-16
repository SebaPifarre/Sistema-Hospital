from werkzeug.exceptions import BadRequest

NUMERO_MAXIMO_POSTGRE = 2147483647


class CampoInvalido(BadRequest):
    """400 por un dato puntual que no pasó la validación.

    Además del mensaje guarda qué campo falló (con el mismo nombre que en el JSON o
    el formulario). La API lo devuelve como ``{"error", "detalle", "campo"}`` y el
    portal muestra el mensaje junto a ese campo. Como es un ``BadRequest``, todo lo
    que ya atrapaba ``BadRequest`` (la app web, la importación CSV) sigue igual.
    """

    def __init__(self, campo, descripcion):
        """
        Args:
            campo: nombre del campo inválido, igual que en el cuerpo de la petición.
            descripcion: mensaje para el usuario.
        """
        super().__init__(descripcion)
        self.campo = campo


def validar_JSON(datos):
    if (not isinstance(datos, dict)):
        raise BadRequest("Se esperaba un objeto JSON")
