import logging
from functools import wraps
from flask import Blueprint, request, jsonify, current_app, g
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from werkzeug.exceptions import BadRequest, Unauthorized, Forbidden
from src.core.validaciones.utils import validar_JSON
from src.core.servicios.servicio_roles import servicio_roles
from src.core.validaciones.validador_login import validar_credenciales, usuario_habilitado
from src.core.servicios.servicio_usuarios import servicio_usuarios

"""Autenticación de la API por token.

El login devuelve un token y el resto de la API lo recibe en el header
``Authorization: Bearer <token>``. El token se firma con SECRET_KEY 
e incluye su fecha, así que expira solo.

Se registra dentro de api_bp para que los errores salgan como JSON:
api_bp.register_blueprint(auth.bp)
"""


logger = logging.getLogger(__name__)

bp = Blueprint("api_auth", __name__, url_prefix="/auth")

TOKEN_EXPIRA_SEGUNDOS = 3600    # igual que la duracion de la sesion de la app web


def serializador():
    """
    Crea el objeto que firma y verifica los tokens de la API configurado con
    secret_key.

    salt="api-auth" separa los tokens de la API de cualquier otra cosa
    firmada con la misma secret_key
    """
    return URLSafeTimedSerializer(current_app.secret_key, salt="api-auth")


def crear_token(usuario):
    """
    Devuleve un token firmado que identifica al usuario y expira solo
    """
    return serializador().dumps({"user_id": usuario.id})


def usuario_del_token():
    """
    Convierte el header de la request en un usuario autenticado.
    Lanza 401 si falta el header, el token esta mal formado, la firma no coincide,
    expiro, o el usuario ya no existe.
    """
    
    encabezado = request.headers.get("Authorization", "")
    esquema, _, token = encabezado.partition(" ")
    if esquema.lower() != "bearer" or not token.strip():
        raise Unauthorized("Falta el token de acceso (header Authorization: Bearer <token>)")
    try:
        contenido = serializador().loads(token.strip(), max_age=TOKEN_EXPIRA_SEGUNDOS)
    except SignatureExpired:
        raise Unauthorized("El token expiró")
    except BadSignature:
        raise Unauthorized("Token inválido")
    
    # busca en la base con user_id y se fija que devuelva un dict, sino None
    usuario = servicio_usuarios.obtener_usuario_id(contenido.get("user_id")) if isinstance(contenido, dict) else None
    if usuario is None or not usuario_habilitado(usuario):
        raise Unauthorized("Token inválido")
    return usuario


def requiere_token(f):
    """
    Deja al usuario autenticado en g.usuario;
    Lanza 401 si se levanta alguna de las excepciones de usuario_del_token.
    """
    @wraps(f)
    def decorada(*args, **kwargs):
        g.usuario = usuario_del_token()
        return f(*args, **kwargs)
    return decorada


def requiere_permiso_api(*nombres_permisos):
    # igual que requiere_permiso de la app web (hay que tener TODOS los permisos), pero con token y errores JSON: 401 / 403
    """
    Hace lo mismo que requiere_permiso de la app privada pero usando el token
    Value error por error del programador si hay un decorador sin permisos.
    Tiene dentro el decorador de requiere_token y le agrega la verificación de permisos.
    Lanza 401 si el token no es valido, 403 si el usuario no tiene los permisos.
    """
    if not nombres_permisos:
        raise ValueError("requiere_permiso_api necesita al menos un permiso")

    def decorador(f):
        @wraps(f)
        @requiere_token
        def decorada(*args, **kwargs):
            if not servicio_roles.rol_tiene_permisos(g.usuario.rol_id, nombres_permisos):
                raise Forbidden("No tiene permisos para realizar esta operación")
            return f(*args, **kwargs)
        return decorada
    return decorador


@bp.get("/me")
@requiere_token
def info():
    """
    Devuleve los datos del usuario autenticado en el token.
    """
    u = g.usuario
    return jsonify(data={
        "id": u.id,
        "nombre": u.nombre,
        "apellido": u.apellido,
        "email": u.correo_electronico,
        "rol": u.tipo_usuario.rol,
        "sector_id": u.sector_id
    }), 200


@bp.post("/login")
def login():
    """
    Recibe request con email y password, valida las credenciales y
    crea el token de acceso.
    Devuelve 400 si faltan datos, 401 si las credenciales no sirven.
    """
    datos = request.get_json(silent=True)
    validar_JSON(datos)
    usuario = validar_credenciales(datos.get("email"), datos.get("password"))    # 400 si faltan datos, 401 si no sirven

    logger.info("Login API exitoso (usuario=%s)", usuario.id)
    return jsonify(data={"token": crear_token(usuario), "tipo": "Bearer", "expira_en": TOKEN_EXPIRA_SEGUNDOS}), 200


@bp.post("/logout")
@requiere_token
def logout():
    """
    Cierra la sesión del usuario actual.
    Medio que no hace nada porque el token expira solo.
    Para esta etapa se deja así.
    """
    logger.info("Sesion API cerrada (usuario=%s)", g.usuario.id)
    return jsonify(mensaje="Sesión cerrada"), 200

