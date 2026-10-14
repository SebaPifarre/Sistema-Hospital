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

def validar_jefes(ids, id_sector=None):
    if (ids and id_sector is not None and not servicio.get_sector_by_id(id_sector).activo):
        raise BadRequest("No se pueden asociar usuarios a un sector inactivo")
    
    jefes = servicio.get_jefes_by_id(ids)
    if (len(jefes) != len(set(ids))):
        raise BadRequest("Alguno de los usuarios seleccionados no existe")
    
    for j in jefes:
        if (j.tipo_usuario.rol != "Jefe de Servicio"):
            raise BadRequest(f"{j.nombre} {j.apellido} no tiene rol Jefe de Servicio")
        if (j.sector_id is not None and j.sector_id != id_sector):
            raise Conflict(f"{j.nombre} {j.apellido} ya está asociado a otro sector")

def validar_personal_asociado(id_sector):
    personal_asociado = servicio_personal.listar_personal_por_sector(id_sector)
    if (personal_asociado):
        raise Conflict("El sector tiene personal asociado")

def validar_usuarios_asociados(id_sector):
    usuarios_asociados = servicio.sector_tiene_usuarios(id_sector)
    if (usuarios_asociados):
        raise Conflict("El sector tiene usuarios asociados")

def validar_pedidos_asociados(id_sector):
    pedidos_asociados = servicio.sector_tiene_pedidos(id_sector)
    if (pedidos_asociados):
        raise Conflict("El sector tiene pedidos asociados")