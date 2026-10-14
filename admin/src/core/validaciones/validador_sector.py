from src.core.servicios.servicio_sectores import ServicioSector as servicio
from src.core.servicios.servicio_personal import ServicioPersonal as servicio_personal
from werkzeug.exceptions import Conflict, BadRequest, NotFound

def validar_sector(nom, desc):
    if ((not isinstance(nom, str)) or (not (1 <= len(nom) <= 100)) or (not (nom.isprintable()))):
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
        if (c is None or c <= 0 or c >= 10000):
            raise BadRequest("El cupo debe estar completo, ser mayor a cero y menor a 10000")

def validar_personal_asociado(id_sector):
    personal_asociado = servicio_personal.listar_personal_por_sector(id_sector)
    if (personal_asociado):
        raise Conflict("El sector tiene personal asociado")