from utils.hashing import hash_password, verify_password
from src.core.database import BaseModel
from src.core.modelos import Usuario, Rol
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func, String
from datetime import datetime
from sqlalchemy  import Mapped, mapped_column, DeclarativeBase
from src.core.database import db
from sqlalchemy import update
# todo: revisar imports


#TODO: agregar descripciones  a las funciones
#TODO: fijarse excepciones o definir nuevas

class servicio_usuarios:
    # devuelve listado de usuarios como lista de python
    async def obtener_usuarios_todos():
        # prepara la consulta
        consulta = db.select(Usuario)
        # execute la ejecuta, scalars transforma las tuplas individuales en objetos de tipo Usuario, all junta la lista
        await db.session.execute(consulta).scalars.all()

    # información de usuario
    async def obtener_usuario_id(id_usuario):
        # asume que existe
        usuario = await db.session.get(Usuario, id_usuario)
        return usuario

    def obtener_usuario_mail(usuario_email:str):
            usuario= Usuario.query.filter_by(correo_electronico = usuario_email).first()
            return usuario

    def existe_usuario_id(id_usuario:int)-> bool:
         return db.session.get(Usuario,id_usuario) is not None
         

    def existe_usuario_mail(correo_electronico:str)-> bool:
         Usuario.query.filter_by(correo_electronico=correo_electronico).first() is not None

    def obtener_rol (self, rol:int):
          return  db.session.get(Rol, rol)
    
    # baja lógica de usuario
    async def eliminar_usuario(id_usuario):
        # TODO : mover validacion
        usuario = await db.session.get(Usuario,id_usuario)
        if(Usuario is None):
            raise ValueError
        usuario.activo = False
        await db.session.commit()


    # def modificar_usuario(id_usuario):
    async def actualizar_usuario(self, usuario_id:int, datos:dict)->Usuario:
        # controlador que llame validador para chequear id existente e email unico, y que jefe de sector tenga sector
        # agregar control de seguridad que verifique que solo se modifican los campos repetidos
        consulta = update(Usuario).where(Usuario.id==usuario_id).values(datos).returning(Usuario)
        usuario_nuevo = await db.session.execute(consulta)
        await db.session.commit()
        return usuario_nuevo
            
    async def crear_usuario(datos:dict)->Usuario:
        # TODO: filtrar campos sensibles
        # el doble asterisco desempaqueta los datos del dict y los convierte en atributos del modelo
        usuario = Usuario(**datos)
        await db.session.add(usuario)
        await db.session.commit()
        # retornarlo hace que sqlalchemy le asigne una id en la bd
        return usuario

    
    async def bloquear_usuario(self, usuario_id:int):
    # validar: que exista y no sea admin
        usuario=self.obtener_usuario_id(usuario_id)
        # cambiar a atributo a eliminado
        usuario.activo=False
        await db.session.commit()

    async def obtener_usuarios_paginados(self, page: int, sort_by: str, order: str):
        query = Usuario.query
        # Lógica de ordenamiento
        if sort_by == 'fecha_creacion':
            if order == 'desc':
                query = query.order_by(Usuario.created_at.desc())
            else:
                query = query.order_by(Usuario.created_at.asc())
        else:
            if order == 'desc':
                query = query.order_by(Usuario.name.desc())
            else:
                query = query.order_by(Usuario.name.asc())
        try:        
        # Paginación estricta de 25 registros
            return query.paginate(page=page, per_page=25, error_out=False)
        except Exception as e:
            raise Exception(f"Error al obtener los usuarios: {str(e)}")

  
