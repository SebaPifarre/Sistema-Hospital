from utils.hashing import hash_password, verify_password
from src.core.database import BaseModel
from src.core.modelos import Usuario
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy  import Mapped, mapped_column, DeclarativeBase
from src.core.database import db
from sqlalchemy import update
# todo: revisar imports


#TODO: agregar descripciones  a las funciones
#TODO: fijarse excepciones o definir nuevas

# devuelve listado de usuarios como lista de python
async def obtener_usuarios_todos():
    # prepara la consulta
    consulta = db.select(Usuario)
    # execute la ejecuta, scalars transforma las tuplas individuales en objetos de tipo Usuario, all junta la lista
    await db.session.execute(consulta).scalars.all()

# información de usuario
async def obtener_usuario(id_usuario):
    # busca elemento por primary key, si no lo encuentra devuelve None
    usuario = await db.session.get(Usuario, id_usuario)
    if(usuario is None):
        raise ValueError
    return usuario

# baja lógica de usuario
async def eliminar_usuario(id_usuario):
    usuario = await db.session.get(Usuario,id_usuario)
    if(Usuario is None):
        raise ValueError
    usuario.activo = False
    await db.session.commit()

# def modificar_usuario(id_usuario):
    
async def crear_usuario(rol_id, correo_electronico, nombre, apellido, dni, contrasenia):
    usuario = Usuario(rol_id=rol_id, 
                      correo_electronico=correo_electronico, 
                      nombre=nombre, 
                      apellido=apellido,
                      dni=dni,
                      # TODO: hashear contraseña
                      contrasenia=hash_password(contrasenia)
    )
    await db.session.add(usuario)
    db.session.commit()
    # retornarlo hace que sqlalchemy le asigne una id en la bd
    return usuario
