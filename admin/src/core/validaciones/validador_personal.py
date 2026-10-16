from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.servicio_sectores import ServicioSector
from werkzeug.exceptions import Conflict, BadRequest, Forbidden, NotFound

ROL_JEFE_SERVICIO = "Jefe de Servicio"

ORDENES = ("apellido", "dni", "fecha")
SENTIDOS = ("asc", "desc")


def validar_existe(id_persona):
    # devuelve la persona o falla con 404 si no existe
    persona = servicio.get_personal_by_id(id_persona)
    if persona is None:
        raise NotFound("Personal no encontrado")
    return persona


def validar_orden(orden, sentido):
    # un orden o sentido desconocido no es un error: se usa el de por defecto
    return (orden if orden in ORDENES else "apellido"), (sentido if sentido in SENTIDOS else "asc")


def cargar_catalogos():
    # los datos contra los que se valida: se cargan una vez y se pueden reutilizar (importacion masiva)
    return {
        "tipos": {t.id: t for t in servicio.get_tipos_personal()},
        "menus": {m.id: m for m in servicio.get_menus()},
        "sectores": {s.id: s for s in ServicioSector.get_all_sectores_activos()},
    }


def es_jefe_de_servicio(usuario):
    return usuario.tipo_usuario.rol == ROL_JEFE_SERVICIO


def validar_consulta(usuario, criterios):
    # devuelve los criterios con los que el usuario puede buscar personal; se llama antes de buscar_personal
    # un Jefe de Servicio solo ve el personal de su sector y los residentes, sin importar el sector que pida
    if not es_jefe_de_servicio(usuario):
        return criterios
    if usuario.sector_id is None:    # sin sector no hay con que acotar la busqueda, y no se puede mostrar todo
        raise Forbidden("El Jefe de Servicio no tiene un sector asignado")
    return {**criterios, "sector_id": None, "sector_o_residentes": usuario.sector_id}


def validar_sector_del_usuario(usuario, sector_id):
    # un Jefe de Servicio solo puede consultar su propio sector; el resto de los roles no tiene esa restriccion
    if es_jefe_de_servicio(usuario) and usuario.sector_id != sector_id:
        raise Forbidden("Solo puede consultar el personal de su propio sector")


def es_residente(tipo):
    return tipo.nombre.strip().lower() == "residente"


def pertenece_al_sector_del_usuario(usuario, persona):
    return persona.sector_id is not None and persona.sector_id == usuario.sector_id


def validar_acceso_persona(usuario, persona):
    # un Jefe de Servicio solo puede ver personal de su sector y residentes
    if es_jefe_de_servicio(usuario) and not (es_residente(persona.tipo_personal) or pertenece_al_sector_del_usuario(usuario, persona)):
        raise Forbidden("No tiene permisos sobre personal de otro sector")


def validar_gestion_persona(usuario, persona):
    # un Jefe de Servicio solo puede modificar o desactivar Personal Fijo de su sector, nunca Residentes
    if es_jefe_de_servicio(usuario) and (es_residente(persona.tipo_personal) or not pertenece_al_sector_del_usuario(usuario, persona)):
        raise Forbidden("Solo puede gestionar personal fijo de su propio sector")


def validar_datos_del_usuario(usuario, form):
    # al crear o modificar, un Jefe de Servicio no puede cargar Residentes ni personal de otro sector.
    # el sector sale del usuario autenticado y no de lo que mande el cliente. Devuelve el form a validar
    if not es_jefe_de_servicio(usuario):
        return form
    if usuario.sector_id is None:
        raise Forbidden("El Jefe de Servicio no tiene un sector asignado")
    tipo = next((t for t in servicio.get_tipos_personal() if t.id == a_int(form.get("id_tipo_personal"))), None)
    if tipo is not None and es_residente(tipo):    # si el tipo no existe lo informa validar_persona
        raise Forbidden("Solo el Servicio de Alimentación puede gestionar residentes")
    sector_pedido = a_int(form.get("sector_id"))
    if sector_pedido is not None and sector_pedido != usuario.sector_id:
        raise Forbidden("Solo puede asignar personal a su propio sector")
    return {**form, "sector_id": str(usuario.sector_id)}


def validar_persona(form, id_actual=None, catalogos=None):
    nombre = form.get("nombre", "").strip()
    apellido = form.get("apellido", "").strip()
    dni = form.get("dni", "").strip()

    validar_datos_basicos(nombre, apellido, dni)
    validar_dni_unico(int(dni), id_actual)

    # si no vienen cargados se buscan recien ahora, para no consultar nada cuando ya fallo una validacion anterior
    # van a venir cargados en el caso de que se haga un import masivo, porque se debe llamar a validar_persona por cada fila del csv
    if catalogos is None:
        catalogos = cargar_catalogos()

    tipo = validar_tipo_personal(a_int(form.get("id_tipo_personal")), catalogos["tipos"])
    menu_id = validar_menu(a_int(form.get("menu_id")), catalogos["menus"])
    sector_id = validar_sector_asignado(a_int(form.get("sector_id")), tipo, catalogos["sectores"],
                                      obtener_sector_actual(id_actual))


    return {"dni": int(dni), "nombre": nombre, "apellido": apellido,
            "id_tipo_personal": tipo.id, "sector_id": sector_id, "menu_id": menu_id}


def validar_datos_basicos(nombre, apellido, dni):
    if not 1 <= len(nombre) <= 100:
        raise BadRequest("El nombre es obligatorio y debe tener entre 1 y 100 caracteres")
    if not 1 <= len(apellido) <= 100:
        raise BadRequest("El apellido es obligatorio y debe tener entre 1 y 100 caracteres")
    if not (dni.isascii() and dni.isdigit() and 7 <= len(dni) <= 8):
        raise BadRequest("El DNI es obligatorio y debe tener 7 u 8 dígitos")


def validar_dni_unico(dni, id_actual=None):
    repetido = servicio.get_personal_by_dni(dni)
    # al crear, un DNI dado de baja se puede reutilizar; al modificar no (dos filas no pueden tener el mismo DNI)
    if (repetido is not None and repetido.id != id_actual
            and (id_actual is not None or not repetido.borrado_logico)):
        raise Conflict("Ya existe una persona registrada con ese DNI")


def validar_tipo_personal(id_tipo, tipos):
    tipo = tipos.get(id_tipo)
    if tipo is None:
        raise BadRequest("El tipo de personal seleccionado no existe")
    return tipo


def validar_menu(menu_id, menus):
    if menu_id not in menus:
        raise BadRequest("El tipo de menú seleccionado no existe")
    return menu_id


def obtener_sector_actual(id_actual):
    persona = servicio.get_personal_by_id(id_actual) if id_actual else None
    return persona.sector_id if persona is not None else None


def validar_sector_asignado(sector_id, tipo, sectores, sector_actual_id=None):
    # el personal fijo necesita sector, los residentes pueden no tenerlo (rotan)
    if sector_id is None:
        if tipo.nombre.strip().lower() != "residente":
            raise BadRequest("El personal fijo debe tener un sector asignado")
    elif sector_id not in sectores and not (sector_id == sector_actual_id and ServicioSector.get_sector_by_id(sector_id)):
        # un sector inactivo solo se acepta si la persona ya lo tenia asignado
        raise BadRequest("El sector seleccionado no existe o esta inactivo")
    return sector_id

def validar_para_eliminar(id_persona):
    # True si se puede eliminar de verdad; False si tiene pedidos asociados y solo corresponde desactivarla
    return not servicio.tiene_pedidos(id_persona)


def a_int(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None
