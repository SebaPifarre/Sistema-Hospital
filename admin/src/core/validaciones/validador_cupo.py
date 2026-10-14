from src.core.servicios.servicio_sectores import ServicioSector as servicio_sector
from src.core.servicios.servicio_tipo_comida import ServicioTipoComida as servicio_comida
from src.core.servicios.servicio_cupos import ServicioCupo as servicio
from werkzeug.exceptions import BadRequest, Conflict, NotFound, Forbidden
from src.core.validaciones.validador_personal import es_jefe_de_servicio

def validar_datos_cupo(datos):
    for campo in ("id_sector", "id_tipo_comida", "cantidad"):
        valor = datos.get(campo)
        if (not isinstance(valor, int) or isinstance(valor, bool) or valor <= 0):
            raise BadRequest(f"{campo} es obligatorio y tiene que ser mayor a cero")
    if (datos["cantidad"] >= 10000):
        raise BadRequest("La cantidad tiene que ser menor a 10000")

def validar_sector_existente_y_activo(id_sector):
    sector = servicio_sector.get_sector_by_id(id_sector)
    if (sector is None):
        raise BadRequest("El sector no existe")
    if (sector.activo == False):
        raise BadRequest("El sector se encuentra desactivado")

def validar_tipo_comida_existente(id_tipo_comida):
    comida = servicio_comida.get_tipo_de_comida_by_id(id_tipo_comida)
    if (comida is None):
        raise BadRequest("El tipo de comida no existe")

def validar_cupo_existente(id_cupo):
    cupo = servicio.get_cupo_by_id(id_cupo)
    if (cupo is None):
        raise NotFound("El cupo no existe")

def validar_cupo_repetido(id_sector, id_tipo_comida, id_actual=None):
    repetido = servicio.get_cupo(id_sector, id_tipo_comida)
    if (repetido is not None and repetido.id != id_actual and (id_actual is not None or not repetido.borrado_logico)):
        raise Conflict("Ya existe un cupo para ese sector y tipo de comida")

def validar_sector_del_jefe(usuario, id_sector):
    if (es_jefe_de_servicio(usuario) and usuario.sector_id is None):
        raise Forbidden("El Jefe de Servicio no tiene un sector asignado")
    if (es_jefe_de_servicio(usuario) and id_sector is not None and id_sector != usuario.sector_id):
        raise Forbidden("El Jefe de Servicio no tiene un sector asignado")