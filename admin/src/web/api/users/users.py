from flask import Blueprint

bp = Blueprint("users", __name__, url_prefix="/users")

@bp.get("/")
def listar_usuarios():
    return 0

@bp.post("/create/")
def crear_usuario():
    return 0

@bp.get("/<int:id_usuario>/")
def mostrar_usuario(id_usuario):
    return 0

@bp.put("/<int:id_usuario>/")
def modificar_usuario(id_usuario):
    return 0

@bp.delete("/<int:id_usuario>/")
def eliminar_usuario(id_usuario):
    return 0



    