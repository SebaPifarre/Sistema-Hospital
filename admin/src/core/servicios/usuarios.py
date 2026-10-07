from src.core.database import BaseModel
from src.core.modelos import Usuario
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy  import Mapped, mapped_column, DeclarativeBase
from src.core.database import db
from sqlalchemy import update
# todo: revisar imports


# listado de usuarios
def obtener_usuarios():
    aux = db.session.get(Usuario)
    if(aux is None): 
        return FileNotFoundError 
    return aux

# información de usuario
def mostrar_usuario(id_usuario):
    aux = db.session.get(Usuario, id_usuario)
    if(aux is None):
        return FileNotFoundError
    return aux

# baja lógica de usuario
def eliminar_usuario(id_usuario):
    try:
        update(Usuario),
        [
           {"id": id_usuario, "activo": False} 
        ]
    except Exception as e:
        print("te la re mandaste")
        # raise e
    return true

# def modificar_usuario(id_usuario):
    

# ???
def crear_usuario()