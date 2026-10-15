from werkzeug.exceptions import BadRequest

def validar_JSON(datos):
    if (not isinstance(datos, dict)):
        raise BadRequest("Se esperaba un objeto JSON")