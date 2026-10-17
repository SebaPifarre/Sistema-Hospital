"""Validación de las credenciales de inicio de sesión.

Lo usan el login de la app privada y el de la API. Las funciones lanzan una
excepción HTTP de werkzeug (400 o 401) si algo no cumple. La respuesta al
usuario no revela si el email existe ni el motivo del rechazo; el motivo real
queda solo en el log.
"""
import logging

import bcrypt
from sqlalchemy import select
from werkzeug.exceptions import BadRequest, Unauthorized

from src.core.database import db
from src.core.modelos import Usuario

logger = logging.getLogger(__name__)

# hash de relleno: si el email no existe se verifica igual contra este, asi tarda lo mismo y no se puede saber que emails estan registrados
HASH_RELLENO = bcrypt.hashpw(b"relleno", bcrypt.gensalt()).decode()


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


def validar_credenciales(email, password):
    """Valida el email y la contraseña y devuelve el usuario que inicia sesión.

    Hay un solo mensaje para todos los motivos del 401, así no se revela si el
    email existe ni si la cuenta está bloqueada. Si el email no existe se
    verifica igual la contraseña contra un hash de relleno, para que la respuesta
    tarde lo mismo. Nunca se loguea la contraseña.

    Args:
        email: email ingresado.
        password: contraseña ingresada, en texto.

    Returns:
        El ``Usuario`` autenticado.

    Raises:
        BadRequest: 400, faltan el email o la contraseña, o no son texto.
        Unauthorized: 401, el email no está registrado, la contraseña no coincide
            o el usuario está bloqueado o dado de baja.
    """
    if not isinstance(email, str) or not isinstance(password, str) or not email or not password:
        raise BadRequest("El email y la contraseña son obligatorios")

    usuario = db.session.scalar(select(Usuario).where(Usuario.correo_electronico == email))
    hash_guardado = usuario.contrasenia if usuario else HASH_RELLENO
    try:
        coincide = bcrypt.checkpw(password.encode(), hash_guardado.encode())
    except ValueError:    # el hash guardado no es un bcrypt valido, o la contraseña supera los 72 bytes
        coincide = False

    if usuario is None:
        rechazar(f"el email {email!r} no esta registrado")    # !r: si trae saltos de linea no puede falsificar lineas del log
    if not coincide:
        rechazar(f"contraseña incorrecta (usuario={usuario.id})")
    if not usuario_habilitado(usuario):
        rechazar(f"el usuario {usuario.id} esta bloqueado o dado de baja")

    logger.info("Login correcto (usuario=%s)", usuario.id)
    return usuario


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
