from utils.hashing import hash_password, verify_password
from src.core.database import db
from src.core.modelos import Usuario, Rol
from flask_sqlalchemy_lite import exists, select, update
from src.core.modelos.servicios_related import pedido, solicitudes, entregas
# todo: revisar imports


#TODO: docstrings de funciones
#TODO: fijarse excepciones o definir nuevas

CAMPOS_PERMITIDOS = {'correo_electronico', 'nombre', 'apellido', 'dni', 'contrasenia', 'sector_id'}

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

    async def obtener_usuario_mail(usuario_email:str):
        usuario= await Usuario.query.filter_by(correo_electronico = usuario_email).first()
        return usuario

    async def existe_usuario_id(id_usuario:int)-> bool:
        return await db.session.get(Usuario,id_usuario) is not None
         

    async def existe_usuario_mail(correo_electronico:str)-> bool:
        return await Usuario.query.filter_by(correo_electronico=correo_electronico).first() is not None

    async def obtener_rol(self, rol:int):
        return await db.session.get(Rol, rol)
    
    # def modificar_usuario(id_usuario):
    async def actualizar_usuario(self, usuario_id:int, datos:dict)->Usuario:
        # controlador que llame validador para chequear id existente e email unico, y que jefe de sector tenga sector (al final no)
        # filtro solo los campos permitidos
        datos_filtrados = {k: v for k, v in datos.items() if k in CAMPOS_PERMITIDOS}
        consulta = update(Usuario).where(Usuario.id==usuario_id).values(datos_filtrados).returning(Usuario)
        usuario_nuevo = await db.session.execute(consulta)
        await db.session.commit()
        return usuario_nuevo
            
    async def crear_usuario(datos:dict)->Usuario:
        # TODO: validar rol 
        # el doble asterisco desempaqueta los datos del dict y los convierte en atributos del modelo
        # cambio: al momento de crear un usuario no hace falta poner un sector
        # solo los jefes de servicio tienen sector
        datos['contrasenia'] = hash_password(datos['contrasenia'])
        usuario = Usuario(**datos)
        await db.session.add(usuario)
        await db.session.commit()
        # retornarlo hace que sqlalchemy le asigne una id en la bd
        return usuario

    # baja lógica de usuario
    async def eliminar_usuario(id_usuario):
        usuario = await db.session.get(Usuario,id_usuario)
        # Habría que cambiar el mail para que pueda usarse en un nuevo usuario?
        usuario.eliminado = True
        await db.session.commit()


    # bloquear: si un usuario no puede ser eliminado es bloqueado (no puede iniciar sesion)
    async def bloquear_usuario(self, usuario_id:int):
    # validar: que exista y no sea admin
        usuario=self.obtener_usuario_id(usuario_id)
        usuario.bloqueado=True
        await db.session.commit()

    async def tiene_pedidos(self,usuario_id:int)->bool:
        consulta = select(exists().where(pedido.id_jefe_de_servicio == usuario_id))
        return await db.session.execute(consulta).scalar() is not None

    async def tiene_solicitudes(self,usuario_id:int):
        consulta = select(exists().where(solicitudes.id_personal == usuario_id ))
        return await db.session.execute(consulta).scalar() is not None
    
    async def tiene_entregas(self,usuario_id:int):
        consulta = select(exists().where(entregas.id_personal_que_entrega == usuario_id or entregas.id_personal_que_recibe == usuario_id))
        return await db.session.execute(consulta).scalar() is not None
    
    async def dar_permiso(self,usuario_id:int, rol_id:int):
        # TODO : validar usuario y rol
        usuario = db.session.get(Usuario,usuario_id)
        usuario.rol_id=rol_id
        await db.session.commit()

    async def obtener_usuarios_paginados(self, page: int, sort_by: str, order: str):
        query = await db.session.query(Usuario)
        try:
            # paginacion de 25 como pedia el enunciado
            per_page = 25
            total = query.count()
            items = query.offset((page - 1) * per_page).limit(per_page).all()
            # dejar clase o mover afuera?
            class Paginador:
                def __init__(self, items, page, total, per_page):
                    self.items = items
                    self.page = page
                    self.total = total
                    self.pages = (total + per_page - 1) // per_page
                    self.has_prev = page > 1
                    self.has_next = page < self.pages
                    self.prev_num = page - 1
                    self.next_num = page + 1    
                def iter_pages(self):
                    return range(1, self.pages + 1)
                
            return Paginador(items, page, total, per_page)
        except Exception as e:
            raise Exception(f"Error al obtener los usuarios: {str(e)}")


