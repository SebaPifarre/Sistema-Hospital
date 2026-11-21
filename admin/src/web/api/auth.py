import logging
from functools import wraps
from flask import Blueprint, request, jsonify, current_app, g
from flask_jwt_extended import (
    JWTManager, create_access_token, verify_jwt_in_request, get_jwt_identity,
    set_access_cookies, unset_jwt_cookies, get_csrf_token, get_jwt,
)
from flask_jwt_extended.exceptions import JWTExtendedException, NoAuthorizationError, CSRFError
from jwt.exceptions import PyJWTError, ExpiredSignatureError
from werkzeug.exceptions import BadRequest, Unauthorized, Forbidden
from src.core.validaciones.utils import validar_JSON
from src.core.servicios.servicio_roles import servicio_roles
from src.core.validaciones.validador_login import validar_credenciales, usuario_habilitado, validar_acceso_portal
from src.core.validaciones.validador_google import validar_id_token_google, usuario_por_email_google
from src.core.servicios.servicio_usuarios import servicio_usuarios
from src.core.servicios.servicio_sectores import ServicioSector

"""Autenticación de la API con JWT (Flask-JWT-Extended).

El login crea un JWT firmado que lleva el id del usuario y su vencimiento, y lo
manda al cliente solo en una cookie HttpOnly: el navegador la devuelve sola y
JavaScript no puede leerla. El token no va en el cuerpo de la respuesta ni se
acepta en el header Authorization.

Junto con ella va la cookie ``csrf_access_token``, que sí es legible: en
POST/PUT/PATCH/DELETE el cliente tiene que mandar su valor en el header
``X-CSRF-TOKEN``. Así un sitio externo, que puede hacer que el navegador mande
la cookie pero no puede leerla, no puede hacer requests en nombre del usuario.

El mismo valor viaja también en el cuerpo de las respuestas de login y de /me
(campo ``csrf_token``). En producción el portal está en otro dominio que la API
y JavaScript no puede leer las cookies de otro dominio: el portal lo toma de
ahí y lo guarda en memoria. Mostrarlo en el cuerpo no lo debilita: un sitio
externo tampoco puede leer las respuestas de la API (CORS solo permite al portal).

La configuración está en config.py (variables JWT_*).

Se registra dentro de api_bp para que los errores salgan como JSON:
api_bp.register_blueprint(auth.bp)
"""


logger = logging.getLogger(__name__)

bp = Blueprint("api_auth", __name__, url_prefix="/auth")

jwt = JWTManager()    # se inicializa en create_app con jwt.init_app(app)


def duracion_de_sesion(usuario):
    """
    Cuánto dura la sesión de un usuario.

    Todos tienen JWT_ACCESS_TOKEN_EXPIRES, menos el Sector Comedor: su tablet queda con la sesión
    abierta todo un turno, así que usa JWT_ACCESS_TOKEN_EXPIRES_COMEDOR.

    Returns:
        timedelta: La duración del token y de las cookies de la sesión.
    """
    if usuario.tipo_usuario.rol == "Sector Comedor":
        return current_app.config["JWT_ACCESS_TOKEN_EXPIRES_COMEDOR"]
    return current_app.config["JWT_ACCESS_TOKEN_EXPIRES"]


def crear_token(usuario):
    """
    Devuelve un JWT firmado que identifica al usuario y expira solo.
    Adentro va solo el id (campo "sub"); el contenido de un JWT se puede leer,
    así que no hay que poner datos sensibles.
    """
    # la extension exige que identity sea texto
    return create_access_token(identity=str(usuario.id), expires_delta=duracion_de_sesion(usuario))


def usuario_del_token():
    """
    Convierte el JWT de la cookie de la request en un usuario autenticado.
    Lanza 401 si falta el token, está mal formado, la firma no coincide, expiró,
    falta el token CSRF, o el usuario ya no existe o no está habilitado.

    Las excepciones de la extensión se traducen a Unauthorized para que salgan
    con el mismo formato JSON que el resto de los errores de la API.
    """
    try:
        verify_jwt_in_request()    # busca el token, verifica firma, vencimiento y CSRF
    except ExpiredSignatureError:
        raise Unauthorized("El token expiró")
    except NoAuthorizationError:
        raise Unauthorized("No hay una sesión iniciada (falta la cookie de sesión)")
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
    Devuleve los datos del usuario autenticado en el token y el token CSRF de la
    sesión, para que el portal lo recupere al recargar la página.
    """
    return jsonify(data=datos_usuario(g.usuario), csrf_token=get_jwt().get("csrf")), 200


def respuesta_con_sesion(usuario):
    """
    Arma la respuesta de un login exitoso: crea el JWT y lo pone en las cookies.
    La usan los dos logins (contraseña y Google), así responden exactamente igual.
    El token va solo en la cookie HttpOnly (más la cookie CSRF); el cuerpo trae
    los datos del usuario, cuántos segundos dura la sesión y el token CSRF.
    """
    token = crear_token(usuario)
    # Estó tengo que ver todavía porque varía en un caso en particular.
    expira_en = int(duracion_de_sesion(usuario).total_seconds())
    respuesta = jsonify(data={
        "expira_en": expira_en,
        "usuario": datos_usuario(usuario),
    }, csrf_token=get_csrf_token(token))
    # cookie HttpOnly con el JWT + cookie csrf_access_token. max_age: que las cookies venzan junto con
    # el token (con JWT_SESSION_COOKIE = False la extension les pone un año por defecto)
    set_access_cookies(respuesta, token, max_age=expira_en)
    return respuesta


@bp.post("/login")
def login():
    """
    Recibe request con email y password, valida las credenciales y
    crea el token de acceso.
    Devuelve 400 si faltan datos, 401 si las credenciales no sirven y 403 si la
    contraseña es correcta pero el usuario no puede usar el portal (bloqueado,
    dado de baja o rol Admin).
    """
    datos = request.get_json(silent=True)
    validar_JSON(datos)
    # 400 si faltan datos, 401 si no sirven. El bloqueo lo informa validar_acceso_portal con un 403
    usuario = validar_credenciales(datos.get("email"), datos.get("password"), rechazar_inhabilitado=False)
    validar_acceso_portal(usuario)

    logger.info("Login API exitoso (usuario=%s)", usuario.id)
    return respuesta_con_sesion(usuario), 200


@bp.post("/google")
def google():
    """
    Inicia sesión con una cuenta de Google.
    Recibe el ID token que devolvió Google Identity Services en el portal
    ({"id_token": "..."}), lo verifica, busca al usuario por el email verificado
    y responde igual que el login con contraseña. No crea usuarios.
    Devuelve 400 si falta el token, 401 si no es válido, 403 si el email no
    corresponde a un usuario que pueda usar el portal y 503 si el login con Google
    no está configurado.
    """
    datos = request.get_json(silent=True)
    validar_JSON(datos)
    email = validar_id_token_google(datos.get("id_token"))    # 400, 401 o 503
    usuario = usuario_por_email_google(email)                 # 403 si no existe o hay más de uno
    validar_acceso_portal(usuario)                            # 403 si está bloqueado o no es del portal

    logger.info("Login API con Google exitoso (usuario=%s)", usuario.id)
    return respuesta_con_sesion(usuario), 200


@bp.post("/logout")
@requiere_token
def logout():
    """
    Cierra la sesión del usuario actual: borra las cookies del JWT y del CSRF.
    El servidor no guarda los tokens: si alguien copió el token antes del logout,
    sigue siendo válido hasta que expire.
    """
    respuesta = jsonify(mensaje="Sesión cerrada")
    unset_jwt_cookies(respuesta)
    logger.info("Sesion API cerrada (usuario=%s)", g.usuario.id)
    return respuesta, 200

