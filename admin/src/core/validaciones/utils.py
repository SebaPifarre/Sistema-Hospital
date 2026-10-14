def validar_JSON(datos):
    if (not isinstance(datos, dict)):
        raise ValueError({"body": "Se esperaba un objeto JSON"})