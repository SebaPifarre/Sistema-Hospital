"""Validaciones del personal, compartidas por la app web, la API y la importación masiva.

Los datos llegan como texto (como en un formulario). Las funciones ``validar_*``
lanzan una excepción HTTP de werkzeug (400, 403, 404, 409) si algo no cumple. Los 400
de un dato puntual son ``CampoInvalido``, que además indica el campo que falló.
"""
from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.servicio_sectores import ServicioSector
from src.core.validaciones.utils import CampoInvalido
from werkzeug.exceptions import Conflict, Forbidden, NotFound

ROL_JEFE_SERVICIO = "Jefe de Servicio"

ORDENES = ("apellido", "dni", "fecha")
SENTIDOS = ("asc", "desc")


def validar_existe(id_persona):
    """Devuelve la persona.
    """
    persona = servicio.get_personal_by_id(id_persona)
    if persona is None:
        raise NotFound("Personal no encontrado")
    return persona


def validar_orden(orden, sentido):
    """Devuelve (orden, sentido) válidos.

    Un valor desconocido no es un error: se usa el de por defecto ("apellido", "asc").
    """
    return (orden if orden in ORDENES else "apellido"), (sentido if sentido in SENTIDOS else "asc")


def cargar_catalogos():
    """Devuelve los datos contra los que se valida: tipos, menús y sectores activos, por id.

    El sector Residentes no se incluye: no se le puede asignar personal.
    Se cargan una vez y se pueden reutilizar (importación masiva).
    """
    return {
        "tipos": {t.id: t for t in servicio.get_tipos_personal()},
        "menus": {m.id: m for m in servicio.get_menus()},
        "sectores": {s.id: s for s in ServicioSector.get_all_sectores_activos() if not s.es_residentes},
    }


def es_jefe_de_servicio(usuario):
    """True si el usuario tiene el rol Jefe de Servicio."""
    return usuario.tipo_usuario.rol == ROL_JEFE_SERVICIO


def validar_consulta(usuario, criterios):
    """Devuelve los criterios con los que el usuario puede buscar personal (antes de buscar_personal).

    Un Jefe de Servicio solo ve personal de su sector y residentes, sin importar el sector que pida.
    Para los demás roles devuelve los criterios sin cambios.

    Raises:
        Forbidden: 403, Jefe de Servicio sin sector asignado.
    """
    if not es_jefe_de_servicio(usuario):
        return criterios
    if usuario.sector_id is None:    # sin sector no hay con que acotar la busqueda, y no se puede mostrar todo
        raise Forbidden("El Jefe de Servicio no tiene un sector asignado")
    return {**criterios, "sector_id": None, "sector_o_residentes": usuario.sector_id}


def validar_sector_del_usuario(usuario, sector_id):
    """Un Jefe de Servicio solo puede consultar su propio sector; los demás roles no tienen esa restricción.

    Raises:
        Forbidden: 403, Jefe de Servicio consultando otro sector.
    """
    if es_jefe_de_servicio(usuario) and usuario.sector_id != sector_id:
        raise Forbidden("Solo puede consultar el personal de su propio sector")


def es_residente(tipo):
    """True si el tipo de personal es Residente."""
    return tipo.nombre.strip().lower() == "residente"


def pertenece_al_sector_del_usuario(usuario, persona):
    """True si la persona tiene sector y es el mismo que el del usuario."""
    return persona.sector_id is not None and persona.sector_id == usuario.sector_id


def validar_acceso_persona(usuario, persona):
    """
    Un Jefe de Servicio solo puede ver personal de su sector y residentes.
    """
    if es_jefe_de_servicio(usuario) and not (es_residente(persona.tipo_personal) or pertenece_al_sector_del_usuario(usuario, persona)):
        raise Forbidden("No tiene permisos sobre personal de otro sector")


def validar_gestion_persona(usuario, persona):
    """
    Un Jefe de Servicio solo puede modificar o dar de baja personal fijo de su sector, nunca residentes.
    """
    if es_jefe_de_servicio(usuario) and (es_residente(persona.tipo_personal) or not pertenece_al_sector_del_usuario(usuario, persona)):
        raise Forbidden("Solo puede gestionar personal fijo de su propio sector")


def validar_datos_del_usuario(usuario, form):
    """Restringe lo que un Jefe de Servicio puede cargar al crear o modificar personal.

    No puede cargar residentes ni personal de otro sector. El sector sale del
    usuario autenticado y no de lo que mande el cliente.
    """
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
    """Valida los datos de una persona al crearla o modificarla.

    Args:
        form: nombre, apellido, dni, id_tipo_personal, sector_id y menu_id, como texto.
        id_actual: id de la persona que se modifica; None al crear.
        catalogos: resultado de ``cargar_catalogos`` si ya se cargó (importación masiva).

    """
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
    """
    Nombre y apellido de 1 a 100 caracteres; DNI de 7 u 8 dígitos.
    """
    if not 1 <= len(nombre) <= 100:
        raise CampoInvalido("nombre", "El nombre es obligatorio y debe tener entre 1 y 100 caracteres")
    if not 1 <= len(apellido) <= 100:
        raise CampoInvalido("apellido", "El apellido es obligatorio y debe tener entre 1 y 100 caracteres")
    if not (dni.isascii() and dni.isdigit() and 7 <= len(dni) <= 8):
        raise CampoInvalido("dni", "El DNI es obligatorio y debe tener 7 u 8 dígitos")


def validar_dni_unico(dni, id_actual=None):
    """Comprueba que ningún otro registro use ese DNI.

    Al crear, el DNI de una persona dada de baja se puede reutilizar.
    """
    repetido = servicio.get_personal_by_dni(dni)
    # al crear, un DNI dado de baja se puede reutilizar; al modificar no (dos filas no pueden tener el mismo DNI)
    if (repetido is not None and repetido.id != id_actual
            and (id_actual is not None or not repetido.borrado_logico)):
        raise Conflict("Ya existe una persona registrada con ese DNI")


def validar_tipo_personal(id_tipo, tipos):
    """Devuelve el tipo de personal con ese id.

    """
    tipo = tipos.get(id_tipo)
    if tipo is None:
        raise CampoInvalido("id_tipo_personal", "El tipo de personal seleccionado no existe")
    return tipo


def validar_menu(menu_id, menus):
    """Devuelve el id del menú si existe.

    """
    if menu_id not in menus:
        raise CampoInvalido("menu_id", "El tipo de menú seleccionado no existe")
    return menu_id


def obtener_sector_actual(id_actual):
    """Devuelve el sector actual de la persona que se modifica, o None (al crear o sin sector)."""
    persona = servicio.get_personal_by_id(id_actual) if id_actual else None
    return persona.sector_id if persona is not None else None


def validar_sector_asignado(sector_id, tipo, sectores, sector_actual_id=None):
    """Devuelve el sector_id si es válido para el tipo de personal.

    El personal fijo necesita sector; los residentes pueden no tenerlo (rotan).
    Un sector inactivo solo se acepta si es el que la persona ya tenía.

    """
    if sector_id is None:
        if tipo.nombre.strip().lower() != "residente":
            raise CampoInvalido("sector_id", "El personal fijo debe tener un sector asignado")
    elif sector_id not in sectores and not (sector_id == sector_actual_id and ServicioSector.get_sector_by_id(sector_id)):
        # un sector inactivo solo se acepta si la persona ya lo tenia asignado
        raise CampoInvalido("sector_id", "El sector seleccionado no existe o esta inactivo")
    return sector_id


def validar_para_eliminar(id_persona):
    """True si se puede eliminar; False si tiene pedidos asociados y solo corresponde desactivarla."""
    return not servicio.tiene_pedidos(id_persona)


def a_int(valor):
    """Convierte a int; devuelve None si no se puede (None, vacío o texto no numérico)."""
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None
