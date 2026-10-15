from functools import wraps
from flask import Blueprint, request, jsonify, current_app, g
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from werkzeug.exceptions import BadRequest, Unauthorized, Forbidden

from src.core.servicios.servicio_roles import servicio_roles
from src.core.validaciones.validador_login import validar_credenciales, usuario_habilitado
from src.web.controllers.auth import obtener_usuario_id

import logging

# endpoints de autenticacion de la API: el login devuelve un token y el resto de la API lo recibe en el header
#   Authorization: Bearer <token>
# el token esta firmado con SECRET_KEY (itsdangerous, ya viene con Flask) y lleva su fecha, asi que expira solo
# se registra dentro de api_bp para que los errores salgan como JSON: api_bp.register_blueprint(auth)

bp = Blueprint("api_auth", __name__, url_prefix="/auth")
logger = logging.getLogger(__name__)

TOKEN_EXPIRA_SEGUNDOS = 3600    # igual que la duracion de la sesion de la app web


def serializador():
    return URLSafeTimedSerializer(current_app.secret_key, salt="api-auth")


def crear_token(usuario):
    return serializador().dumps({"user_id": usuario.id})


def usuario_del_token():
    # 401 si falta el header, el token esta mal formado, la firma no coincide, expiro, o el usuario ya no existe
    encabezado = request.headers.get("Authorization", "")
    esquema, _, token = encabezado.partition(" ")
    if esquema.lower() != "bearer" or not token.strip():
        raise Unauthorized("Falta el token de acceso (header Authorization: Bearer <token>)")
    try:
        contenido = serializador().loads(token.strip(), max_age=TOKEN_EXPIRA_SEGUNDOS)
    except SignatureExpired:
        logger.warning("Token expirado para el header Authorization: Bearer")
        raise Unauthorized("El token expiró")
    except BadSignature:
        logger.warning("Token inválido para el header Authorization: Bearer")
        raise Unauthorized("Token inválido")
    usuario = obtener_usuario_id(contenido.get("user_id")) if isinstance(contenido, dict) else None
    if usuario is None or not usuario_habilitado(usuario):
        logger.warning("Token inválido: usuario inexistente o bloqueado/eliminado/dado de baja")
        raise Unauthorized("Token inválido")
    return usuario


def requiere_token(f):
    # deja al usuario autenticado en g.usuario; el 401 sale antes de evaluar cualquier otra regla
    @wraps(f)
    def decorada(*args, **kwargs):
        g.usuario = usuario_del_token()
        return f(*args, **kwargs)
    return decorada


def requiere_permiso_api(*nombres_permisos):
    # igual que requiere_permiso de la app web (hay que tener TODOS los permisos), pero con token y errores JSON: 401 / 403
    if not nombres_permisos:
        logger.error("El decorador no reecibio permisos")
        raise ValueError("requiere_permiso_api necesita al menos un permiso")

    def decorador(f):
        @wraps(f)
        @requiere_token
        def decorada(*args, **kwargs):
            if not servicio_roles.rol_tiene_permisos(g.usuario.rol_id, nombres_permisos):
                logger.warning("Usuario %s sin permisos %s", g.usuario.id, nombres_permisos)    
                raise Forbidden("No tiene permisos para realizar esta operación")
            return f(*args, **kwargs)
        return decorada
    return decorador


@bp.post("/login")
def login():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        logger.warning("Login API: se esperaba JSON, se recibio %s", type(datos).__name__)
        raise BadRequest("Se esperaba un objeto JSON")
    usuario = validar_credenciales(datos.get("email"), datos.get("password"))    # 400 si faltan datos, 401 si no sirven

    return jsonify(data={"token": crear_token(usuario), "tipo": "Bearer", "expira_en": TOKEN_EXPIRA_SEGUNDOS}), 200


@bp.post("/logout")
@requiere_token
def logout():
    # el token es sin estado: el servidor no guarda nada, asi que "cerrar sesion" lo hace el cliente descartando el token
    # TODO: para invalidarlo de verdad antes de que expire hace falta una lista de tokens revocados
    return jsonify(mensaje="Sesión cerrada"), 200

