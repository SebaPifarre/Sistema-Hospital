from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.servicio_sectores import ServicioSector
from werkzeug.exceptions import Conflict, BadRequest

def validar_persona(form, id_actual=None):
        
        nombre = form.get("nombre", "").strip()
        apellido = form.get("apellido", "").strip()
        dni = form.get("dni", "").strip()

        if not 1 <= len(nombre) <= 100:
            raise BadRequest("El nombre es obligatorio y debe tener entre 1 y 100 caracteres")
        if not 1 <= len(apellido) <= 100:
            raise BadRequest("El apellido es obligatorio y debe tener entre 1 y 100 caracteres")
        if not (dni.isascii() and dni.isdigit() and 7 <= len(dni) <= 8):
            raise BadRequest("El DNI es obligatorio y debe tener 7 u 8 dígitos")

        repetido = servicio.get_personal_by_dni(int(dni))
        if repetido is not None and repetido.id != id_actual:
            raise Conflict("Ya existe una persona registrada con ese DNI")

        tipos = {t.id: t for t in servicio.get_tipos_personal()}
        tipo = tipos.get(a_int(form.get("id_tipo_personal")))
        if tipo is None:
            raise BadRequest("El tipo de personal seleccionado no existe")

        menu_id = a_int(form.get("menu_id"))
        if menu_id not in {m.id for m in servicio.get_menus()}:
            raise BadRequest("El tipo de menú seleccionado no existe")

        # el personal fijo necesita sector, los residentes pueden no tenerlo (rotan)
        sector_id = a_int(form.get("sector_id"))
        if sector_id is None:
            if tipo.nombre.strip().lower() != "residente":
                raise BadRequest("El personal fijo debe tener un sector asignado")
        elif sector_id not in {s.id for s in ServicioSector.get_all_sectores()}:
            raise BadRequest("El sector seleccionado no existe")

        # me falta corroborar que el usuario que está agregando puede agregar en el sector selccionado

        return {"dni": int(dni), "nombre": nombre, "apellido": apellido,
                "id_tipo_personal": tipo.id, "sector_id": sector_id, "menu_id": menu_id}


def a_int(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None
