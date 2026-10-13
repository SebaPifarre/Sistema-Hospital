from werkzeug.exceptions import Conflict, BadRequest, NotFound
def validar_JSON(datos):
    if (not isinstance(datos, dict)):
        raise BadRequest({"body": "Se esperaba un objeto JSON"})