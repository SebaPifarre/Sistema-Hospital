import bcrypt
from sqlalchemy import select
from werkzeug.exceptions import BadRequest, Unauthorized

from src.core.database import db
from src.core.modelos import Usuario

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

    if usuario is None or not coincide or not usuario_habilitado(usuario):
        raise Unauthorized("Credenciales inválidas")
    return usuario
