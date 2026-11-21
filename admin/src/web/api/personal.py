import math
from flask import Blueprint, request, jsonify, g
from werkzeug.exceptions import BadRequest, NotFound

from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.validaciones import validador_personal as validador
from src.core.validaciones.validador_sector import validar_sector_existente
from src.web.controllers.personal import leer_criterios
from src.web.api.auth import requiere_permiso_api

"""
Endpoints de la API para gestionar el personal

Todos requieren token Bearer y el permiso indicado en cada endpoint.
Un Jefe de Servicio solo puede ver y gestionar personal de su sector.
"""
bp = Blueprint("api_personal", __name__)


def listar(criterios):
    """
    Usa los criterios para filtrar dependiendo los campos de la solicitud.
    También maneja la paginación.
    Cree una función aparte porque lo usan varios de los endpoints
    """

    # igual que el listado de la app web: misma cantidad por pagina (configuracion del sistema)
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    por_pagina = Paginacion_Service().obtener_paginacion().elementos_por_pagina
    personal, total = servicio.buscar_personal(criterios, pagina=pagina, por_pagina=por_pagina)
    paginas = max(math.ceil(total / por_pagina), 1)
    return jsonify(data=[p.to_dict() for p in personal], pagina=pagina, paginas=paginas, total=total), 200


@bp.get("/personal")
@requiere_permiso_api("personal_index")
def get_personal():
    """
    Usa listar para armar el listado en base a los criterios de filtrado que
    se reciben. 
    """
    return listar(validador.validar_consulta(g.usuario, leer_criterios()))


@bp.get("/personal/<int:id_personal>")
@requiere_permiso_api("personal_show")
def get_persona(id_personal):
    """
    Devuelve la información de un personal específico.
    Tiene que validar que el personal sea del sector del usuario del token.
    """
    persona = obtener_persona(id_personal)
    validador.validar_acceso_persona(g.usuario, persona)
    return jsonify(data=persona.to_dict()), 200


@bp.get("/sectores/<int:id_sector>/personal")
@requiere_permiso_api("personal_index")
def get_personal_de_sector(id_sector):
    """
    Lista el personal activo de un sector, paginado.
    Permite buscar por nombre, apellido o DNI.

    Errores:
        403 si el usuario del token es un Jefe de Servicio de otro sector
        404 si el sector no existe
    """
    validador.validar_sector_del_usuario(g.usuario, id_sector)
    validar_sector_existente(id_sector)

    criterios = {
        "sector_id": id_sector,
        "activo": True,
        "texto": request.args.get("texto", "").strip() or None,
        "dni": request.args.get("dni", "").strip() or None,
    }

    return listar(criterios)


@bp.post("/personal")
@requiere_permiso_api("personal_new")
def crear_persona():
    """
    Crea un nuevo personal.
    De nuevo valida que el personal sea del sector del usuario del token.
    """
    datos = validador.validar_persona(validador.validar_datos_del_usuario(g.usuario, leer_cuerpo()))
    persona = servicio.create_personal(**datos)
    return jsonify(data=persona.to_dict()), 201


@bp.put("/personal/<int:id_personal>")
@requiere_permiso_api("personal_update")
def modificar_persona(id_personal):
    """
    Modifica la información de un personal específico.
    Tiene que validar que el personal sea del sector del usuario del token.
    """
    validador.validar_gestion_persona(g.usuario, obtener_persona(id_personal))
    cuerpo = validador.validar_datos_del_usuario(g.usuario, leer_cuerpo())
    datos = validador.validar_persona(cuerpo, id_personal)   # se comporta igual que modificar en la app web
    servicio.modify_personal(id_personal, **datos)
    return jsonify(data=obtener_persona(id_personal).to_dict()), 200


@bp.delete("/personal/<int:id_personal>")
@requiere_permiso_api("personal_destroy")
def eliminar_persona(id_personal):
    """
    Elimina un personal específico, o lo desactiva si tiene pedidos asociados (igual que la app web).
    Tiene que validar que el personal sea del sector del usuario del token.
    Si tiene pedidos pendientes se desactiva y no se elimina.
    """
    validador.validar_gestion_persona(g.usuario, obtener_persona(id_personal))
    if validador.validar_para_eliminar(id_personal):
        persona = servicio.eliminar_personal(id_personal)
        mensaje = "Persona eliminada"
    else:
        persona = servicio.desactivar_personal(id_personal)
        mensaje = "La persona tenía pedidos asociados y fue desactivada"
    return jsonify(data=persona.to_dict(), mensaje=mensaje), 200


@bp.get("/personal/tipos")
@requiere_permiso_api("personal_index")
def get_tipos_personal():
    """
    Obtiene la lista de tipos de personal.
    """
    return jsonify(data=[{"id": t.id, "nombre": t.nombre} for t in servicio.get_tipos_personal()]), 200


@bp.get("/personal/menus")
@requiere_permiso_api("personal_index")
def get_menus():
    """
    Obtiene la lista de menús disponibles para el personal.
    """
    return jsonify(data=[{"id": m.id, "nombre": m.name, "descripcion": m.descripcion} for m in servicio.get_menus()]), 200


def obtener_persona(id_personal):
    """
    Busca un personal usando su id.
    Es un helper para get/modificar/elminiar-persona
    """
    persona = servicio.get_personal_by_id(id_personal)
    if persona is None:
        raise NotFound("Persona no encontrada")
    return persona


def leer_cuerpo():
    """
    Lee el cuerpo de la solicitud y lo convierte a un diccionario.
    Helper que usan el crear y modificar persona.
    """
    cuerpo = request.get_json(silent=True)
    if not isinstance(cuerpo, dict):
        raise BadRequest("Se esperaba un objeto JSON")
    # el validador de la app web trabaja con texto (como llega de un formulario), asi que se pasan los valores a texto
    return {clave: "" if valor is None else str(valor) for clave, valor in cuerpo.items()}


