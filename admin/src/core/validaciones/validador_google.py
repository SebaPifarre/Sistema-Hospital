"""Validación del inicio de sesión con Google (POST /api/auth/google).

El portal obtiene con Google Identity Services un ID token: un JWT firmado por
Google que dice qué cuenta inició sesión. Acá se verifica ese token y se busca
al usuario local con su email. Google solo acredita quién es la persona; si puede
usar el portal lo decide después validar_acceso_portal (validador_login.py).

Nunca se confía en un email que mande el cliente: el email sale del ID token,
después de verificar su firma. El token no se guarda ni se loguea.
"""
import logging

import requests
from flask import current_app
from google.auth import exceptions as google_exceptions
from google.auth.transport.requests import Request
from google.oauth2 import id_token
from werkzeug.exceptions import BadRequest, Forbidden, ServiceUnavailable, Unauthorized

from src.core.servicios.servicio_usuarios import servicio_usuarios

logger = logging.getLogger(__name__)

# una sola sesión HTTP para bajar las claves públicas de Google: reutiliza la conexión
TRANSPORTE = Request(session=requests.Session())

# margen por si el reloj del servidor y el de Google no coinciden exactamente
TOLERANCIA_RELOJ_SEGUNDOS = 10


def validar_id_token_google(token):
    """Verifica el ID token de Google y devuelve el email de la cuenta.

    google-auth comprueba la firma con las claves públicas de Google, que el
    emisor (iss) sea Google, que la audiencia (aud) sea nuestro Client ID y que
    no esté vencido (exp). Además se exige que Google haya verificado el email.

    Args:
        token: el ID token que mandó el portal, tal como lo devolvió Google.

    Returns:
        El email de la cuenta de Google, en minúsculas.

    Raises:
        BadRequest: 400, falta el token o no es texto.
        ServiceUnavailable: 503, falta GOOGLE_CLIENT_ID en la configuración o no
            se pudieron obtener las claves de Google.
        Unauthorized: 401, el token es inválido, está vencido, es para otra
            aplicación o el email no está verificado.
    """
    if not isinstance(token, str) or not token:
        raise BadRequest("El ID token de Google es obligatorio")

    client_id = current_app.config.get("GOOGLE_CLIENT_ID")
    if not client_id:
        # sin Client ID, google-auth no chequearia la audiencia y aceptaria tokens de cualquier app
        logger.error("Login con Google rechazado: falta configurar GOOGLE_CLIENT_ID")
        raise ServiceUnavailable("El inicio de sesión con Google no está disponible")

    try:
        datos = id_token.verify_oauth2_token(
            token, TRANSPORTE, audience=client_id, clock_skew_in_seconds=TOLERANCIA_RELOJ_SEGUNDOS
        )
    except google_exceptions.TransportError:
        logger.error("Login con Google: no se pudieron obtener las claves publicas de Google")
        raise ServiceUnavailable("El inicio de sesión con Google no está disponible")
    except (ValueError, google_exceptions.GoogleAuthError) as error:
        # solo el tipo: algunos mensajes de google-auth incluyen el token completo
        rechazar_token(f"ID token invalido ({type(error).__name__})")

    email = datos.get("email")
    if not isinstance(email, str) or not email:
        rechazar_token("el ID token no tiene email")
    if datos.get("email_verified") is not True:
        rechazar_token(f"el email {email!r} no esta verificado por Google")

    return email.lower()


def usuario_por_email_google(email):
    """Busca el usuario local que corresponde al email de la cuenta de Google.

    La búsqueda no distingue mayúsculas, porque Google devuelve el email en
    minúsculas y en la base puede estar cargado distinto. Como la base no exige
    que el email sea único, si coincide con más de un usuario se rechaza en vez de
    elegir uno. No se crean usuarios: los da de alta el Administrador.

    Args:
        email: email verificado por Google, en minúsculas.

    Returns:
        El ``Usuario`` con ese email.

    Raises:
        Forbidden: 403, no hay ningún usuario con ese email o hay más de uno.
    """
    usuarios = servicio_usuarios.obtener_usuarios_mail_sin_mayusculas(email)

    if not usuarios:
        logger.warning("Login con Google rechazado: el email %r no esta registrado", email)
        raise Forbidden("Tu cuenta no está registrada. Solicitá el alta al Administrador.")
    if len(usuarios) > 1:
        logger.error("Login con Google rechazado: el email %r corresponde a mas de un usuario", email)
        raise Forbidden("No se pudo identificar tu cuenta. Contactá al Administrador.")
    return usuarios[0]


def rechazar_token(motivo):
    """Registra el rechazo de un ID token y lanza el 401.

    Args:
        motivo: por qué se rechazó. No debe incluir el token.

    Raises:
        Unauthorized: 401, siempre, con el mismo mensaje.
    """
    logger.warning("Login con Google fallido: %s", motivo)
    raise Unauthorized("El inicio de sesión con Google no es válido")
