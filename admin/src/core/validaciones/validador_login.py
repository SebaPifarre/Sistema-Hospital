"""Validación de las credenciales de inicio de sesión y del acceso al portal.

Lo usan el login de la app privada y los de la API (con contraseña y con
Google). Las funciones lanzan una excepción HTTP de werkzeug (400, 401 o 403)
si algo no cumple.

Mientras la persona no demostró quién es (contraseña incorrecta), la respuesta
no revela si el email existe ni el motivo del rechazo: el motivo real queda solo
en el log. Una vez que lo demostró (contraseña correcta o cuenta de Google
verificada), validar_acceso_portal le explica por qué no puede entrar, porque
solo le habla de su propia cuenta.
"""
import logging

import bcrypt
from werkzeug.exceptions import BadRequest, Forbidden, Unauthorized

from src.core.servicios.servicio_usuarios import servicio_usuarios

logger = logging.getLogger(__name__)

# hash de relleno: si el email no existe se verifica igual contra este, asi tarda lo mismo y no se puede saber que emails estan registrados
HASH_RELLENO = bcrypt.hashpw(b"relleno", bcrypt.gensalt()).decode()

# roles que pueden usar el portal (la API). Mismos textos que seed.py y portal/src/utils/roles.js
ROLES_PORTAL = ("Jefe de Servicio", "Servicio Alimentación", "Sector Comedor")


def usuario_habilitado(usuario):
    """Indica si el usuario puede usar el sistema.

    Un usuario dado de baja o bloqueado no puede iniciar sesión ni seguir usando
    una sesión o un token que ya tenía.

    Args:
        usuario: el ``Usuario`` a comprobar.

    Returns:
        True si no está dado de baja (``borrado_logico``) ni bloqueado.
    """
    return not (usuario.borrado_logico or usuario.bloqueado)


def validar_credenciales(email, password, rechazar_inhabilitado=True):
    """Valida el email y la contraseña y devuelve el usuario que inicia sesión.

    Hay un solo mensaje para todos los motivos del 401, así no se revela si el
    email existe. Si el email no existe se verifica igual la contraseña contra un
    hash de relleno, para que la respuesta tarde lo mismo. Nunca se loguea la
    contraseña.

    Args:
        email: email ingresado.
        password: contraseña ingresada, en texto.
        rechazar_inhabilitado: True (app privada) rechaza con el 401 genérico a un
            usuario bloqueado o dado de baja. False (API) lo deja pasar para que
            validar_acceso_portal le responda un 403 con el motivo.

    Returns:
        El ``Usuario`` autenticado.

    Raises:
        BadRequest: 400, faltan el email o la contraseña, o no son texto.
        Unauthorized: 401, el email no está registrado, la contraseña no coincide
            o (con rechazar_inhabilitado) el usuario está bloqueado o dado de baja.
    """
    if not isinstance(email, str) or not isinstance(password, str) or not email or not password:
        raise BadRequest("El email y la contraseña son obligatorios")

    usuario = servicio_usuarios.obtener_usuario_mail(email)
    hash_guardado = usuario.contrasenia if usuario else HASH_RELLENO
    try:
        coincide = bcrypt.checkpw(password.encode(), hash_guardado.encode())
    except ValueError:    # el hash guardado no es un bcrypt valido, o la contraseña supera los 72 bytes
        coincide = False

    if usuario is None:
        rechazar(f"el email {email!r} no esta registrado")    # !r: si trae saltos de linea no puede falsificar lineas del log
    if not coincide:
        rechazar(f"contraseña incorrecta (usuario={usuario.id})")
    if rechazar_inhabilitado and not usuario_habilitado(usuario):
        rechazar(f"el usuario {usuario.id} esta bloqueado o dado de baja")

    logger.info("Login correcto (usuario=%s)", usuario.id)
    return usuario


def validar_acceso_portal(usuario):
    """Comprueba que un usuario ya autenticado pueda usar el portal (la API).

    Se llama después de que la persona demostró quién es (contraseña correcta o
    cuenta de Google verificada), por eso el 403 explica el motivo: solo le habla
    de su propia cuenta. Lo usan POST /api/auth/login y POST /api/auth/google.

    Args:
        usuario: el ``Usuario`` autenticado.

    Raises:
        Forbidden: 403, el usuario está bloqueado o dado de baja, o su rol no es
            Jefe de Servicio, Servicio Alimentación ni Sector Comedor.
    """
    if not usuario_habilitado(usuario):
        logger.warning("Acceso al portal rechazado: el usuario %s esta bloqueado o dado de baja", usuario.id)
        raise Forbidden("Tu cuenta está bloqueada. Contactá al Administrador.")
    if usuario.tipo_usuario.rol not in ROLES_PORTAL:
        logger.warning("Acceso al portal rechazado: el usuario %s tiene rol %r", usuario.id, usuario.tipo_usuario.rol)
        raise Forbidden("Tu usuario no tiene acceso al portal. Usá la aplicación de administración.")


def rechazar(motivo):
    """Registra el rechazo de un login y lanza el 401.

    El log dice el motivo real; la respuesta al usuario es siempre la misma para
    no revelar nada.

    Args:
        motivo: por qué se rechazó. No debe incluir la contraseña.

    Raises:
        Unauthorized: 401, siempre, con el mensaje "Credenciales inválidas".
    """
    logger.warning("Login fallido: %s", motivo)
    raise Unauthorized("Credenciales inválidas")
