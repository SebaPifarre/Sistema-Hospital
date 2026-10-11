from src.core.servicios.servicio_sectores import ServicioSector as servicio
from werkzeug.exceptions import Conflict, BadRequest, NotFound

def validar_sector(nom, desc):
    if (not isinstance(nom, str) or not 1 <= len(nom) <= 100):
        raise BadRequest("El nombre es obligatorio y debe tener entre 1 y 100 caracteres")
    if (not isinstance(desc, str) or len(desc) > 200):
        raise BadRequest("La descripcion es obligatoria y no puede superar los 200 caracteres")

def validar_sector_existente(id):
    sector_modificar = servicio.get_sector_by_id(id)
    if (sector_modificar is None):
        raise NotFound("Sector no encontrado")

def validar_nombre_repetido(nombre, id_actual=None):
    repetido = servicio.get_sector_by_nombre(nombre)
    if (repetido is not None and repetido.id != id_actual):
        raise Conflict("El nombre del sector ya se encuentra registrado")

def validar_cupos(cupos):
    for c in cupos.values():
        if (c is None or c <= 0):
            raise BadRequest("El cupo debe estar completo y ser mayor a cero")