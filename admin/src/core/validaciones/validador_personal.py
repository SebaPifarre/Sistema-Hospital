from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.servicio_sectores import ServicioSector
from werkzeug.exceptions import Conflict, BadRequest


def cargar_catalogos():
    # los datos contra los que se valida: se cargan una vez y se pueden reutilizar (importacion masiva)
    return {
        "tipos": {t.id: t for t in servicio.get_tipos_personal()},
        "menus": {m.id: m for m in servicio.get_menus()},
        "sectores": {s.id: s for s in ServicioSector.get_all_sectores_activos()},
    }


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

    # me falta corroborar que el usuario que está agregando puede agregar en el sector selccionado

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
    if repetido is not None and repetido.id != id_actual:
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


def a_int(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None
