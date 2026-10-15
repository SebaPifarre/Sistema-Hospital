from src.core.utils.hashing import hash_password, verify_password
from src.core.database import db
from src.core.modelos import Usuario
from sqlalchemy import exists, select, update, func, or_
from src.core.modelos.servicios_related import pedido, solicitudes, entregas
# todo: revisar imports

# TODO: docstrings de funciones
# TODO: estandarizar excepciones 
# TODO: cambiar metodo de paginacion
# TODO: revisar si hay que filtrar campos antes de crear el usuario
# TODO: revisar otros TODOs

CAMPOS_PERMITIDOS = {'correo_electronico', 'nombre', 'apellido', 'dni', 'contrasenia', 'sector_id'}

FILTROS_PERMITIDOS = {
    'texto': lambda v: or_(
        Usuario.nombre.ilike(f"%{v}%"), 
        Usuario.apellido.ilike(f"%{v}%"), 
        Usuario.correo_electronico.ilike(f"%{v}%"),
    ),
    'dni': lambda v: Usuario.dni == v,
    'activo': lambda v: Usuario.activo == v,  
    'rol_id': lambda v: Usuario.rol_id == v, 
    'sector_id': lambda v: Usuario.sector_id == v
    }


CAMPOS_ORDEN = {
    "id": (Usuario.id,),
    "email": (Usuario.correo_electronico,Usuario.id),
    "apellido": (Usuario.apellido,Usuario.nombre),
    "fecha": (Usuario.created_at, Usuario.id)
}


class servicio_usuarios:
    async def obtener_usuarios_todos() -> list:
    # devuelve listado de usuarios como lista de python
        # el manejador de contexto de python permite trabajar con la sesión de la BBDD,
        # si todo sale bien hace commit de los cambios al final. Si falla algo, hace un rollback
        # de las transacciones y propaga la excepción
        with db.session.begin():
            # prepara la consulta
            consulta = db.select(Usuario)
            # execute la ejecuta, scalars transforma las tuplas individuales en objetos de tipo Usuario, all junta la lista
            lista = await db.session.execute(consulta).scalars.all()
        return lista

    
    async def obtener_usuario_id(id_usuario) -> Usuario:
    # devuelve usuario con la id recibida, None si no existe
        with db.session.begin():
            usuario = await db.session.get(Usuario, id_usuario)
        return usuario

    async def obtener_usuario_mail(usuario_email:str) -> Usuario:    
    # devuelve usuario con el mail recibido, None si no existe
        with db.session.begin():
            usuario = await Usuario.query.filter_by(correo_electronico = usuario_email).first()
            return usuario
    
    async def existe_usuario_id(id_usuario:int) -> bool:
    # devuelve True si existe usuario con la id recibida, sino False
        with db.session.begin():
            return await db.session.get(Usuario,id_usuario) is not None
         

    async def existe_usuario_mail(correo_electronico:str) -> bool:
    # devuelve True si existe usuario con el mail recibido, sino False
        with db.session.begin():
            return await Usuario.query.filter_by(correo_electronico=correo_electronico).first() is not None


    async def actualizar_usuario(self, usuario_id:int, datos:dict) -> Usuario:
    # actualiza el usuario con la id y los datos recibidos y lo retorna
        # filtro los datos para evitar la modificación de campos sensibles
        datos_filtrados = {k: v for k, v in datos.items() if k in CAMPOS_PERMITIDOS}
        if 'contrasenia' in datos:
            datos['contrasenia'] = hash_password(datos['contrasenia'])
        with db.session.begin():
            consulta = update(Usuario).where(Usuario.id==usuario_id).values(datos_filtrados).returning(Usuario)
            usuario_nuevo = db.session.execute(consulta)
        return usuario_nuevo
            
    async def crear_usuario(datos:dict) -> Usuario:
    # crea un usuario con los datos recibidos y lo retorna
        # TODO: validar rol 
        # el doble asterisco desempaqueta los datos del dict y los convierte en atributos del modelo
        # cambio: al momento de crear un usuario no hace falta poner un sector
        # solo los jefes de servicio tienen sector
        datos['contrasenia'] = hash_password(datos['contrasenia'])
        usuario = Usuario(**datos)
        with db.session.begin():
            await db.session.add(usuario)
        # retornarlo hace que sqlalchemy le asigne una id en la bd
        return usuario


    async def eliminar_usuario(id_usuario):
    # elimina lógicamente el usuario recibido por id
        with db.session.begin():
            usuario = await db.session.get(Usuario,id_usuario)
            # Habría que cambiar el mail para que pueda usarse en un nuevo usuario?
            usuario.borrado_logico = True
        
    # bloquear: si un usuario no puede ser eliminado es bloqueado (no puede iniciar sesion)
    async def bloquear_usuario(self, id_usuario:int):
        # bloquea el usuario recibido por id
        with db.session.begin():
            usuario = await db.session.get(Usuario, id_usuario)
            usuario.bloqueado=True


    async def tiene_pedidos(self,usuario_id:int) -> bool:
    # devuelve True si el usuario recibido por id tiene pedidos (vigentes?), sino False
        with db.session.begin():
            consulta = select(exists().where(pedido.id_jefe_de_servicio == usuario_id))
            return await db.session.execute(consulta).scalar() is not None

    async def tiene_solicitudes(self,usuario_id:int) -> bool:
    # devuelve True si el usuario recibido por id tiene solicitudes (vigentes?), sino False
        with db.session.begin():
            consulta = select(exists().where(solicitudes.id_personal == usuario_id))
            return await db.session.execute(consulta).scalar() is not None
    
    async def tiene_entregas(self,usuario_id:int)->bool:
    # devuelve True si el usuario recibido por id tiene entregas (vigentes?), sino False
        with db.session.begin():
            consulta = select(exists().where(entregas.id_personal_que_entrega == usuario_id or entregas.id_personal_que_recibe == usuario_id))
            return await db.session.execute(consulta).scalar() is not None
    
    async def dar_permiso(self,usuario_id:int, rol_id:int):
    # asigna el rol recibido por id al usuario recibido por id
        # TODO : validar usuario y rol
        with db.session.begin():    
            usuario = db.session.get(Usuario,usuario_id)
            usuario.rol_id=rol_id

'''
    TODO: borrar cuando este chequeado todo
    async def obtener_usuarios_paginados(self, page: int):
        with db.session.begin():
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
'''

def obtener_usuarios_paginados(filtros:list,sort_by:str,orden:str,pagina=1, por_pagina=25):

    with db.session.begin():

        # devuelve una máscara de bits por cada filtro
        condiciones = [FILTROS_PERMITIDOS[campo](valor) for campo, valor in filtros.items()
                       if valor is not None and campo in FILTROS_PERMITIDOS]

        # Elegir criterio de orden y desempate
        columna_orden, columna_desempate = CAMPOS_ORDEN.get(sort_by,CAMPOS_ORDEN['apellido'])

        # ordenar descendiente si hace falta
        if orden.lower() == "desc":
            columna_orden = columna_orden.desc()
            columna_desempate = columna_desempate.desc()
        
        consulta = select(Usuario).where(*condiciones).order_by(columna_orden,columna_desempate)

        # Calcular el total de resultados 
        # order_by(None) quita el ordenamiento temporalmente para hacer el count() más rápido.
        total_resultados = db.session.scalar(
            select(func.count()).select_from(consulta.order_by(None).subquery())
        )
        
        # 3. Aplicar paginación (offset y limit).
        offset = (pagina - 1) * por_pagina
        usuarios_paginados = db.session.scalars(
            consulta.offset(offset).limit(por_pagina)
        ).all()
        
    # 4. Retornar la lista de usuarios y el número total.
        return usuarios_paginados, total_resultados


# asociar a un sector (creo que ya no)

# busqueda por correo, nombre, apellido, dni, activo, rol, sector o servicio
# combinables
# resultados ordenables por fecha, apellido y nombre, correo, asc y esc