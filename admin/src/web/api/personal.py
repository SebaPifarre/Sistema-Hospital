import math
from flask import Blueprint, request, jsonify, session
from werkzeug.exceptions import BadRequest, NotFound, Unauthorized, Forbidden

from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.validaciones import validador_personal as validador
from src.core.validaciones.validador_sector import validar_sector_existente
from src.web.controllers.personal import leer_criterios
from src.web.controllers.auth import obtener_usuario_id

# endpoints de la API de personal, devuelven JSON
# TODO(auth): todavia no hay autenticacion. Cuando exista, cada endpoint debe validar el rol del usuario (ver TODO de cada uno)

bp = Blueprint("api_personal", __name__)

# lo tengo hasta que saque los datos de la sesion
ROL_JEFE_SERVICIO = "Jefe de Servicio"


@bp.get("/personal")
def get_personal():
    criterios = leer_criterios()
    usuario = usuario_logueado()
    if usuario.tipo_usuario.rol == ROL_JEFE_SERVICIO:
        # un Jefe de Servicio solo ve personal de su sector y residentes: el sector del pedido (?sector=) se ignora
        if usuario.sector_id is None:
            raise Forbidden("El Jefe de Servicio no tiene un sector asignado")    # sin esto el filtro no se aplicaria y veria todo
        criterios["sector_id"] = None
        criterios["sector_o_residentes"] = usuario.sector_id
    return listar(criterios)


@bp.get("/personal/<int:id_personal>")
def get_persona(id_personal):
    # TODO(auth): un Jefe de Servicio solo puede ver personal de su sector o residentes (403 en otro caso)
    return jsonify(data=obtener_persona(id_personal).to_dict()), 200


@bp.get("/sectores/<int:id_sector>/personal")
def get_personal_de_sector(id_sector):
    # TODO(auth): un Jefe de Servicio solo puede pedir su propio sector (403 en otro caso)
    validar_sector_existente(id_sector)
    return listar({"sector_id": id_sector, "activo": True})


@bp.post("/personal")
def crear_persona():
    # TODO(auth): un Jefe de Servicio solo crea Personal Fijo de su propio sector, nunca Residentes (403)
    datos = validador.validar_persona(leer_cuerpo())
    persona = servicio.create_personal(**datos)
    return jsonify(data=persona.to_dict()), 201


@bp.put("/personal/<int:id_personal>")
def modificar_persona(id_personal):
    # TODO(auth): un Jefe de Servicio solo modifica Personal Fijo de su sector, sin trasladarlo ni tocar Residentes (403)
    obtener_persona(id_personal)
    datos = validador.validar_persona(leer_cuerpo(), id_personal)   # se comporta igual que modificar en la app web
    servicio.modify_personal(id_personal, **datos)
    return jsonify(data=obtener_persona(id_personal).to_dict()), 200


@bp.delete("/personal/<int:id_personal>")
def desactivar_persona(id_personal):
    # TODO(auth): un Jefe de Servicio solo opera sobre Personal Fijo de su sector (403)
    # por ahora siempre se desactiva; no se borra de verdad porque todavia no se mira el historial de pedidos
    obtener_persona(id_personal)
    persona = servicio.deactivate_personal(id_personal)
    return jsonify(data=persona.to_dict(), mensaje="Persona desactivada"), 200


@bp.get("/personal/tipos")
def get_tipos_personal():
    return jsonify(data=[{"id": t.id, "nombre": t.nombre} for t in servicio.get_tipos_personal()]), 200


@bp.get("/personal/menus")
def get_menus():
    return jsonify(data=[{"id": m.id, "nombre": m.name, "descripcion": m.descripcion} for m in servicio.get_menus()]), 200


def usuario_logueado():
    # el usuario de la sesion; si no hay sesion (o el usuario ya no existe / esta dado de baja) es 401
    usuario_id = session.get("user_id")
    usuario = obtener_usuario_id(usuario_id) if usuario_id else None
    if usuario is None or usuario.borrado_logico:
        raise Unauthorized("Debe iniciar sesión")
    return usuario


def obtener_persona(id_personal):
    persona = servicio.get_personal_by_id(id_personal)
    if persona is None:
        raise NotFound("Persona no encontrada")
    return persona


def leer_cuerpo():
    cuerpo = request.get_json(silent=True)
    if not isinstance(cuerpo, dict):
        raise BadRequest("Se esperaba un objeto JSON")
    # el validador de la app web trabaja con texto (como llega de un formulario), asi que se pasan los valores a texto
    return {clave: "" if valor is None else str(valor) for clave, valor in cuerpo.items()}


def listar(criterios):
    # igual que el listado de la app web: misma cantidad por pagina (configuracion del sistema)
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    por_pagina = Paginacion_Service().obtener_paginacion().elementos_por_pagina
    personal, total = servicio.buscar_personal(criterios, pagina=pagina, por_pagina=por_pagina)
    paginas = max(math.ceil(total / por_pagina), 1)
    return jsonify(data=[p.to_dict() for p in personal], pagina=pagina, paginas=paginas, total=total), 200
