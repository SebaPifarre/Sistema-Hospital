from werkzeug.exceptions import BadRequest

NUMERO_MAXIMO_POSTGRE = 2147483647

def validar_JSON(datos):
    if (not isinstance(datos, dict)):
        raise BadRequest("Se esperaba un objeto JSON")