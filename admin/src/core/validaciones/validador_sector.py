"""
Validaciones de sectores.

Cada función lanza una excepción HTTP de werkzeug si la regla no se cumple:
el controlador web la muestra como mensaje y la API la devuelve como JSON.
"""
from src.core.servicios.servicio_sectores import ServicioSector as servicio
from src.core.servicios.servicio_personal import ServicioPersonal as servicio_personal
from werkzeug.exceptions import Conflict, BadRequest, NotFound

def validar_sector(nom, desc):
    """
    Valida el nombre y la descripción de un sector.

    Args:
        nom (str): Nombre del sector, ya sin espacios al principio y al final.
        desc (str): Descripción del sector; puede estar vacía.

    Raises:
        BadRequest: Si el nombre está vacío, supera los 100 caracteres o tiene
            caracteres no imprimibles, o si la descripción supera los 200.
    """
    if ((not isinstance(nom, str)) or (not (1 <= len(nom) <= 100)) or (not (nom.isprintable()))):
        raise BadRequest("El nombre es obligatorio y debe tener entre 1 y 100 caracteres")
    if (not isinstance(desc, str) or len(desc) > 200):
        raise BadRequest("La descripcion no puede superar los 200 caracteres")

def validar_sector_existente(id):
    """
    Valida que un sector exista y no esté eliminado.

    Args:
        id (int): Id del sector.

    Raises:
        NotFound: Si el sector no existe o fue eliminado.
    """
    sector_modificar = servicio.get_sector_by_id(id)
    if (sector_modificar is None):
        raise NotFound("Sector no encontrado")

def validar_nombre_repetido(nombre, id_actual=None):
    """
    Valida que ningún otro sector tenga el mismo nombre, sin distinguir mayúsculas.

    Args:
        nombre (str): Nombre a validar.
        id_actual (int | None): Id del sector que se modifica. Si el id queda
        en none es porq se esta creando

    Raises:
        Conflict: Si otro sector no eliminado ya tiene ese nombre.
    """
    repetido = servicio.get_sector_by_nombre(nombre)
    if (repetido is not None and repetido.id != id_actual):
        raise Conflict("El nombre del sector ya se encuentra registrado")

def validar_jefes(ids, id_sector=None):
    """
    Valida los Jefes de Servicio que se quieren asociar a un sector.

    Args:
        ids (list<int>): Ids de los usuarios elegidos en el formulario.
        id_sector (int | None): Sector que se modifica; None al .

    Raises:
        BadRequest: Si el sector está inactivo, si algún id no existe o si algún
            usuario no tiene rol Jefe de Servicio.
        Conflict: Si algún jefe ya está asociado a otro sector.
    """
    if (ids and id_sector is not None and not servicio.get_sector_by_id(id_sector).activo):
        raise BadRequest("No se pueden asociar usuarios a un sector inactivo")
    if (ids and id_sector is not None and servicio.get_sector_by_id(id_sector).es_residentes):
        raise BadRequest("No se pueden asociar Jefes de Servicio al sector Residentes")
        
    jefes = servicio.get_jefes_by_id(ids)
    if (len(jefes) != len(set(ids))):
        raise BadRequest("Alguno de los usuarios seleccionados no existe")
    
    for j in jefes:
        if (j.tipo_usuario.rol != "Jefe de Servicio"):
            raise BadRequest(f"{j.nombre} {j.apellido} no tiene rol Jefe de Servicio")
        if (j.sector_id is not None and j.sector_id != id_sector):
            raise Conflict(f"{j.nombre} {j.apellido} ya está asociado a otro sector")

def validar_personal_asociado(id_sector):
    """
    Valida que un sector no tenga personal asociado.

    Args:
        id_sector (int): Id del sector.

    Raises:
        Conflict: Si el sector tiene personal asociado.
    """
    personal_asociado = servicio_personal.listar_personal_por_sector(id_sector)
    if (personal_asociado):
        raise Conflict("El sector tiene personal asociado")

def validar_no_es_residentes(id_sector):
    """
    Valida que el sector no sea el de Residentes, antes de eliminarlo.

    Ese sector lo crea el seed con la marca es_residentes y desde la app no se puede
    volver a crear con la marca, así que eliminarlo deja sin lugar a los almuerzos de residentes.

    Args:
        id_sector (int): Id del sector.

    Raises:
        Conflict: Si el sector es el de Residentes.
    """
    sector = servicio.get_sector_by_id(id_sector)
    if (sector is not None and sector.es_residentes):
        raise Conflict("El sector Residentes no se puede eliminar: ahí se registran los almuerzos de los residentes")

def validar_usuarios_asociados(id_sector):
    """
    Valida que un sector no tenga usuarios asociados, antes de eliminarlo o desactivarlo.

    Args:
        id_sector (int): Id del sector.

    Raises:
        Conflict: Si el sector tiene usuarios no eliminados y asociados.
    """
    usuarios_asociados = servicio.sector_tiene_usuarios(id_sector)
    if (usuarios_asociados):
        raise Conflict("El sector tiene usuarios asociados")

def validar_pedidos_asociados(id_sector):
    """
    Valida que un sector no tenga pedidos, antes de eliminarlo.

    Args:
        id_sector (int): Id del sector.

    Raises:
        Conflict: Si el sector tiene pedidos no eliminados, aunque sean viejos.
    """
    pedidos_asociados = servicio.sector_tiene_pedidos(id_sector)
    if (pedidos_asociados):
        raise Conflict("El sector tiene pedidos asociados")