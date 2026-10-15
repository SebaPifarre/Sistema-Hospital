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
    # un usuario dado de baja, eliminado o bloqueado no puede iniciar sesion ni seguir usando una sesion o token que ya tenia
    return not (usuario.borrado_logico or usuario.eliminado or usuario.bloqueado)


def validar_credenciales(email, password):
    # lo usan el login de la app privada y el de la API: devuelve el usuario o lanza la excepcion HTTP que corresponda
    # (400 si faltan datos, 401 si las credenciales no sirven). Un solo mensaje para todos los motivos del 401, asi no se
    # revela si el email existe ni si la cuenta esta bloqueada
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
        rechazar(f"el usuario {usuario.id} esta bloqueado, eliminado o dado de baja")

    logger.info("Login correcto (usuario=%s)", usuario.id)
    return usuario


def rechazar(motivo):
    # el log dice el motivo real; la respuesta al usuario es siempre la misma para no revelar nada. Nunca se loguea la contraseña
    logger.warning("Login fallido: %s", motivo)
    raise Unauthorized("Credenciales inválidas")
