from src.core.servicios.servicio_sectores import ServicioSector as servicio

def validar_sector(nom, desc):
    errores = {}
    if (not isinstance(nom, str) or not 1 <= len(nom) <= 100):
        errores["nombre"] = "El nombre es obligatorio y debe tener entre 1 y 100 caracteres"
    if (not isinstance(desc, str) or len(desc) > 200):
        errores["descripcion"] = "La descripcion es obligatoria y no puede superar los 200 caracteres"
    if errores:
        raise ValueError(errores)

def validar_sector_existente(id):
    sector_modificar = servicio.get_sector_by_id(id)
    if (sector_modificar is None):
        raise LookupError("Sector no encontrado")