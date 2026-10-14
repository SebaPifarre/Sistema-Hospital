from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.servicio_sectores import ServicioSector
from werkzeug.exceptions import Conflict, BadRequest

def validar_mensaje(mensaje :str):
    if not mensaje or mensaje.strip() == "":
        raise ValueError("El mensaje no puede estar vacío")
    if len(mensaje) > 255:
        raise ValueError("el mensaje es demasiado largo")

def validar_cantidad_pag(paginacion:int):
    if paginacion <= 0 :
        raise ValueError("la paginacion debe ser mayor a 0")
    if paginacion > 100 :
            raise ValueError("la paginacion dpuede ser como maximo 100")
    