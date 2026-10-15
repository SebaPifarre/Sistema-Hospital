from src.core.utils.hashing import hash_password, verify_password
from src.core.database import db
from src.core.modelos import Usuario, Solicitud, Pedido, Entrega
from sqlalchemy import exists, select, update, func, or_
# todo: revisar imports

# TODO: docstrings de funciones
# TODO: estandarizar excepciones 
# TODO: cambiar metodo de paginacion
# TODO: revisar si hay que filtrar campos antes de crear el usuario
# TODO: revisar otros TODOs
# TODO: fix comparacion entre id_personal e id_usuario (NO SON LO MISMO)

CAMPOS_PERMITIDOS = {'correo_electronico', 'nombre', 'apellido', 'dni', 'contrasenia', 'sector_id'}

FILTROS_PERMITIDOS = {
    'texto': lambda v: or_(
        Usuario.nombre.ilike(f"%{v}%"), 
        Usuario.apellido.ilike(f"%{v}%"), 
        Usuario.correo_electronico.ilike(f"%{v}%"),
    ),
    'dni': lambda v: Usuario.dni == v,
    'activo': lambda v: Usuario.borrado_logico == (not v),  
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
    def obtener_usuarios_todos() -> list:
    # devuelve listado de usuarios como lista de python
        # prepara la consulta
        consulta = db.select(Usuario)
        # execute la ejecuta, scalars transforma las tuplas individuales en objetos de tipo Usuario, all junta la lista
        lista = db.session.execute(consulta).scalars.all()
        return lista

    
    def obtener_usuario_id(id_usuario) -> Usuario:
    # devuelve usuario con la id recibida, None si no existe
        usuario = db.session.get(Usuario, id_usuario)
        return usuario

    def obtener_usuario_mail(usuario_email:str) -> Usuario:    
    # devuelve usuario con el mail recibido, None si no existe
        usuario = db.session.scalars(
            select(Usuario).where(Usuario.correo_electronico == usuario_email)
            ).first()
        return usuario
    
    def existe_usuario_id(id_usuario:int) -> bool:
    # devuelve True si existe usuario con la id recibida, sino False
        return db.session.get(Usuario,id_usuario) is not None
         

    def existe_usuario_mail(correo_electronico:str) -> bool:
    # devuelve True si existe usuario con el mail recibido, sino False
        return db.session.scalars(
            select(Usuario).where(Usuario.correo_electronico == correo_electronico)
            ).first() is not None


    def actualizar_usuario(usuario_id:int, datos:dict) -> Usuario:
    # actualiza el usuario con la id y los datos recibidos y lo retorna
        # filtro los datos para evitar la modificación de campos sensibles
        datos_filtrados = {k: v for k, v in datos.items() if k in CAMPOS_PERMITIDOS}
        if 'contrasenia' in datos:
            datos['contrasenia'] = hash_password(datos['contrasenia'])
        consulta = update(Usuario).where(Usuario.id==usuario_id).values(datos_filtrados).returning(Usuario)
        usuario_nuevo = db.session.execute(consulta)
        db.session.commit()
        return usuario_nuevo
            
    def crear_usuario(datos:dict) -> Usuario:
    # crea un usuario con los datos recibidos y lo retorna
        # TODO: validar rol 
        # el doble asterisco desempaqueta los datos del dict y los convierte en atributos del modelo
        # cambio: al momento de crear un usuario no hace falta poner un sector
        # solo los jefes de servicio tienen sector
        datos['contrasenia'] = hash_password(datos['contrasenia'])
        usuario = Usuario(**datos)
        db.session.add(usuario)
        db.session.commit()
        # retornarlo hace que sqlalchemy le asigne una id en la bd
        return usuario


    def eliminar_usuario(id_usuario):
    # elimina lógicamente el usuario recibido por id
        usuario = db.session.get(Usuario,id_usuario)
        # Habría que cambiar el mail para que pueda usarse en un nuevo usuario?
        usuario.borrado_logico = True
        db.session.commit()

    # bloquear: si un usuario no puede ser eliminado es bloqueado (no puede iniciar sesion)
    def bloquear_usuario(id_usuario:int):
        # bloquea el usuario recibido por id
        usuario = db.session.get(Usuario, id_usuario)
        usuario.bloqueado=True
        db.session.commit()

    def desbloquear_usuario(id_usuario:int):
            # bloquea el usuario recibido por id
            usuario = db.session.get(Usuario, id_usuario)
            usuario.bloqueado=False
            db.session.commit()

    """
    Personal no es lo mismo que usuario
    Actualmente, ningun usuario tiene asociados pedidos, solicitudes o entregas, ya que son todas
    entidades independientes de quien las crea
    para hacer un chequeo habria que asociarlas con una fk a la id_usuario


    def tiene_pedidos(id_usuario:int) -> bool:
    # devuelve True si el usuario recibido por id tiene pedidos (vigentes?), sino False
        usuario = db.session.get(Usuario,id_usuario)
        if usuario.id_sector is None:
            return False
        consulta = select(exists().where(Pedido.id_sector == usuario.id_sector))
        return db.session.execute(consulta).scalar()

    def tiene_solicitudes(usuario_id:int) -> bool:
    # devuelve True si el usuario recibido por id tiene solicitudes (vigentes?), sino False
        consulta = select(exists().where(Solicitud.id_personal == usuario_id))
        return db.session.execute(consulta).scalar()
    
    def tiene_entregas(usuario_id:int)->bool:
    # devuelve True si el usuario recibido por id tiene entregas (vigentes?), sino False
        consulta = select(
            exists().where(
                or_(
                    Entrega.id_personal_que_entrega == usuario_id,
                    Entrega.id_personal_que_recibe == usuario_id,
                )
             )
        )
        return db.session.execute(consulta).scalar()
    """

    def dar_permiso(usuario_id:int, rol_id:int):
    # asigna el rol recibido por id al usuario recibido por id
        # TODO : validar usuario y rol
        usuario = db.session.get(Usuario,usuario_id)
        usuario.rol_id=rol_id
        db.session.commit()
  
    def obtener_usuarios_paginados(filtros:list,sort_by:str,orden:str,pagina=1, por_pagina=25):
    # Obtiene la lista paginada de usuarios del stitema, con los filtros y el orden aplicados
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


'''
    TODO: borrar cuando este chequeado todo
     def obtener_usuarios_paginados(self, page: int):
        query = db.session.query(Usuario)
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


# asociar a un sector (creo que ya no)

# busqueda por correo, nombre, apellido, dni, activo, rol, sector o servicio
# combinables
# resultados ordenables por fecha, apellido y nombre, correo, asc y esc