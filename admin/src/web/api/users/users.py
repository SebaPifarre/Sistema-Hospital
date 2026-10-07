from flask import Blueprint, jsonify
from core.servicios import usuarios as funciones_usuario
bp = Blueprint("users", __name__, url_prefix="/users")

@bp.get("/")
def listar_usuarios():
    return jsonify(funciones_usuario.obtener_usuarios)

# ????
@bp.post("/create/")
def crear_usuario():
    funciones_usuario
    return 0

@bp.get("/<int:id_usuario>/")
def mostrar_usuario(id_usuario):
    return jsonify(funciones_usuario.mostrar_usuario)

# ????
@bp.put("/<int:id_usuario>/")
def modificar_usuario(id_usuario):
    return 0

@bp.delete("/<int:id_usuario>/")
def eliminar_usuario(id_usuario):
    return 0



    