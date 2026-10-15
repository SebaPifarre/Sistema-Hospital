from functools import wraps
from flask import Blueprint, request, jsonify, current_app, g
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from werkzeug.exceptions import BadRequest, Unauthorized, Forbidden
from src.core.validaciones.utils import validar_JSON
from src.core.servicios.servicio_roles import servicio_roles
from src.web.controllers.auth import check_user, obtener_usuario_id

# endpoints de autenticacion de la API: el login devuelve un token y el resto de la API lo recibe en el header
#   Authorization: Bearer <token>
# el token esta firmado con SECRET_KEY (itsdangerous, ya viene con Flask) y lleva su fecha, asi que expira solo
# se registra dentro de api_bp para que los errores salgan como JSON: api_bp.register_blueprint(auth)

bp = Blueprint("api_auth", __name__, url_prefix="/auth")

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
        raise Unauthorized("El token expiró")
    except BadSignature:
        raise Unauthorized("Token inválido")
    usuario = obtener_usuario_id(contenido.get("user_id")) if isinstance(contenido, dict) else None
    if usuario is None or usuario.borrado_logico:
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
    datos = request.get_json(silent=True)
    validar_JSON(datos)
    email, password = datos.get("email"), datos.get("password")
    if not isinstance(email, str) or not isinstance(password, str) or not email or not password:
        raise BadRequest("El email y la contraseña son obligatorios")

    usuario = check_user(email, password)
    if usuario is None or usuario.borrado_logico:    # el mismo mensaje en ambos casos, para no revelar si el email existe
        raise Unauthorized("Credenciales inválidas")

    return jsonify(data={"token": crear_token(usuario), "tipo": "Bearer", "expira_en": TOKEN_EXPIRA_SEGUNDOS}), 200


@bp.post("/logout")
@requiere_token
def logout():
    # el token es sin estado: el servidor no guarda nada, asi que "cerrar sesion" lo hace el cliente descartando el token
    # TODO: para invalidarlo de verdad antes de que expire hace falta una lista de tokens revocados
    return jsonify(mensaje="Sesión cerrada"), 200

