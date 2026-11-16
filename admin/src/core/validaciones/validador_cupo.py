"""
Validaciones de cupos para la API (/api/quotas).

Cada función lanza una excepción HTTP de werkzeug si la regla no se cumple,
y la API la devuelve como JSON con su código.
"""
from src.core.servicios.servicio_sectores import ServicioSector as servicio_sector
from src.core.servicios.servicio_tipo_comida import ServicioTipoComida as servicio_comida
from src.core.servicios.servicio_cupos import ServicioCupo as servicio
from werkzeug.exceptions import Conflict, NotFound, Forbidden
from src.core.validaciones.utils import CampoInvalido
from src.core.validaciones.validador_personal import es_jefe_de_servicio

def validar_datos_cupo(datos):
    """
    Valida los campos del body JSON de un cupo.

    Args:
        datos (dict): Body con id_sector, id_tipo_comida y cantidad.

    Raises:
        CampoInvalido: 400 si falta algún campo, si alguno no es un entero mayor a cero o si la cantidad llega a 10000.
    """
    for campo in ("id_sector", "id_tipo_comida", "cantidad"):
        valor = datos.get(campo)
        if (not isinstance(valor, int) or isinstance(valor, bool) or valor <= 0):
            raise CampoInvalido(campo, f"{campo} es obligatorio y tiene que ser mayor a cero")
    if (datos["cantidad"] >= 10000):
        raise CampoInvalido("cantidad", "La cantidad tiene que ser menor a 10000")

def validar_sector_existente_y_activo(id_sector):
    """
    Valida que el sector de un cupo exista y esté activo.

    Devuelve 400 si el secotr no esta.

    Args:
        id_sector (int): Id del sector.

    Raises:
        CampoInvalido: 400 si el sector no existe, fue eliminado o está inactivo.
    """
    sector = servicio_sector.get_sector_by_id(id_sector)
    if (sector is None):
        raise CampoInvalido("id_sector", "El sector no existe")
    if (sector.activo == False):
        raise CampoInvalido("id_sector", "El sector se encuentra desactivado")
    if (sector.es_residentes):
        raise CampoInvalido("id_sector", "El sector de residentes no puede tener cupos asignados")

def validar_tipo_comida_existente(id_tipo_comida):
    """
    Valida que exista el tipo de comida de un cupo que mandan.

    Args:
        id_tipo_comida (int): Id del tipo de comida.

    Raises:
        CampoInvalido: 400 si el tipo de comida no existe.
    """
    comida = servicio_comida.get_tipo_de_comida_by_id(id_tipo_comida)
    if (comida is None):
        raise CampoInvalido("id_tipo_comida", "El tipo de comida no existe")

def validar_cupo_existente(id_cupo):
    """
    Valida que un cupo exista y no este eliminado.

    Args:
        id_cupo (int): Id del cupo.

    Raises:
        NotFound: Si el cupo no existe, fue eliminado o su sector fue eliminado.
    """
    cupo = servicio.get_cupo_by_id(id_cupo)
    if (cupo is None):
        raise NotFound("El cupo no existe")

def validar_cupo_repetido(id_sector, id_tipo_comida, id_actual=None):
    """
    Valida que no haya otro cupo para el mismo sector y tipo de comida.

    Cuando se crea, un cupo eliminado con esa combinación no cuenta: create_cupo lo
    restaura.

    Args:
        id_sector (int): Id del sector.
        id_tipo_comida (int): Id del tipo de comida.
        id_actual (int | None): Id del cupo que se modifica, para que no choque
            consigo mismo; None al crear uno nuevo.

    Raises:
        Conflict: Si ya existe otro cupo para ese sector y tipo de comida.
    """
    repetido = servicio.get_cupo(id_sector, id_tipo_comida)
    if (repetido is not None and repetido.id != id_actual and (id_actual is not None or not repetido.borrado_logico)):
        raise Conflict("Ya existe un cupo para ese sector y tipo de comida")

def validar_sector_del_jefe(usuario, id_sector):
    """
    Valida que un Jefe de Servicio consulte los cupos de el.

    Para los demás no hace nada.

    Args:
        usuario (Usuario): Usuario que hace la petición.
        id_sector (int | None): Sector pedido; None si no se filtró por sector.

    Raises:
        Forbidden: Si el Jefe de Servicio no tiene sector asignado o pide otro sector.
    """
    if (es_jefe_de_servicio(usuario) and usuario.sector_id is None):
        raise Forbidden("El Jefe de Servicio no tiene un sector asignado")
    if (es_jefe_de_servicio(usuario) and id_sector is not None and id_sector != usuario.sector_id):
        raise Forbidden("No puede consultar cupos de otro sector")