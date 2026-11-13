import logging
from functools import wraps
from flask import Blueprint, request, jsonify, current_app, g
from flask_jwt_extended import (
    JWTManager, create_access_token, verify_jwt_in_request, get_jwt_identity,
    set_access_cookies, unset_jwt_cookies,
)
from flask_jwt_extended.exceptions import JWTExtendedException, NoAuthorizationError, CSRFError
from jwt.exceptions import PyJWTError, ExpiredSignatureError
from werkzeug.exceptions import BadRequest, Unauthorized, Forbidden
from src.core.validaciones.utils import validar_JSON
from src.core.servicios.servicio_roles import servicio_roles
from src.core.validaciones.validador_login import validar_credenciales, usuario_habilitado
from src.core.servicios.servicio_usuarios import servicio_usuarios
from src.core.servicios.servicio_sectores import ServicioSector

"""Autenticación de la API con JWT (Flask-JWT-Extended).

El login crea un JWT firmado que lleva el id del usuario y su vencimiento, y lo
manda al cliente de dos formas:

- en una cookie HttpOnly (el portal Vue): el navegador la devuelve sola y
  JavaScript no puede leerla. Junto con ella va la cookie ``csrf_access_token``,
  que sí es legible: en POST/PUT/PATCH/DELETE el cliente tiene que mandar su
  valor en el header ``X-CSRF-TOKEN``.
- en el cuerpo de la respuesta, para clientes que no son un navegador (curl,
  Postman), que lo mandan en el header ``Authorization: Bearer <token>``.

La configuración está en config.py (variables JWT_*).

Se registra dentro de api_bp para que los errores salgan como JSON:
api_bp.register_blueprint(auth.bp)
"""


logger = logging.getLogger(__name__)

bp = Blueprint("api_auth", __name__, url_prefix="/auth")

jwt = JWTManager()    # se inicializa en create_app con jwt.init_app(app)


def crear_token(usuario):
    """
    Devuelve un JWT firmado que identifica al usuario y expira solo.
    Adentro va solo el id (campo "sub"); el contenido de un JWT se puede leer,
    así que no hay que poner datos sensibles.
    """
    return create_access_token(identity=str(usuario.id))    # la extension exige que identity sea texto


def usuario_del_token():
    """
    Convierte el JWT de la request (cookie o header Authorization) en un usuario autenticado.
    Lanza 401 si falta el token, está mal formado, la firma no coincide, expiró,
    falta el token CSRF (cuando vino por cookie), o el usuario ya no existe o no está habilitado.

    Las excepciones de la extensión se traducen a Unauthorized para que salgan
    con el mismo formato JSON que el resto de los errores de la API.
    """
    try:
        verify_jwt_in_request()    # busca el token, verifica firma, vencimiento y CSRF
    except ExpiredSignatureError:
        raise Unauthorized("El token expiró")
    except NoAuthorizationError:
        raise Unauthorized("Falta el token de acceso (cookie de sesión o header Authorization: Bearer <token>)")
    except CSRFError:
        raise Unauthorized("Falta el token CSRF o no coincide (header X-CSRF-TOKEN)")
    except (JWTExtendedException, PyJWTError):
        raise Unauthorized("Token inválido")

    try:
        id_usuario = int(get_jwt_identity())
    except (TypeError, ValueError):
        raise Unauthorized("Token inválido")

    usuario = servicio_usuarios.obtener_usuario_id(id_usuario)
    if usuario is None or not usuario_habilitado(usuario):
        raise Unauthorized("Token inválido")
    return usuario


def datos_usuario(u):
    """
    Datos del usuario que se devuelven al cliente (login y /me).
    Incluye el nombre del sector para mostrarlo en la barra del portal
    (solo los Jefes de Servicio tienen sector; los demás reciben None).
    """
    sector = ServicioSector.get_sector_by_id(u.sector_id) if u.sector_id else None
    return {
        "id": u.id,
        "nombre": u.nombre,
        "apellido": u.apellido,
        "email": u.correo_electronico,
        "rol": u.tipo_usuario.rol,
        "sector_id": u.sector_id,
        "sector": sector.nombre if sector else None
    }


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
    return jsonify(data=datos_usuario(g.usuario)), 200


@bp.post("/login")
def login():
    """
    Recibe request con email y password, valida las credenciales y
    crea el token de acceso.
    El token va en la cookie HttpOnly (más la cookie CSRF) y también en el cuerpo.
    Devuelve 400 si faltan datos, 401 si las credenciales no sirven.
    """
    datos = request.get_json(silent=True)
    validar_JSON(datos)
    usuario = validar_credenciales(datos.get("email"), datos.get("password"))    # 400 si faltan datos, 401 si no sirven

    token = crear_token(usuario)
    # Estó tengo que ver todavía porque varía en un caso en particular.
    expira_en = int(current_app.config["JWT_ACCESS_TOKEN_EXPIRES"].total_seconds())
    respuesta = jsonify(data={
        "token": token,
        "tipo": "Bearer",
        "expira_en": expira_en,
        "usuario": datos_usuario(usuario),
    })
    # cookie HttpOnly con el JWT + cookie csrf_access_token. max_age: que las cookies venzan junto con
    # el token (con JWT_SESSION_COOKIE = False la extension les pone un año por defecto)
    set_access_cookies(respuesta, token, max_age=expira_en)

    logger.info("Login API exitoso (usuario=%s)", usuario.id)
    return respuesta, 200


@bp.post("/logout")
@requiere_token
def logout():
    """
    Cierra la sesión del usuario actual: borra las cookies del JWT y del CSRF.
    El servidor no guarda los tokens, así que un token que se mandaba por header
    sigue siendo válido hasta que expire; ese cliente tiene que descartarlo.
    """
    respuesta = jsonify(mensaje="Sesión cerrada")
    unset_jwt_cookies(respuesta)
    logger.info("Sesion API cerrada (usuario=%s)", g.usuario.id)
    return respuesta, 200

