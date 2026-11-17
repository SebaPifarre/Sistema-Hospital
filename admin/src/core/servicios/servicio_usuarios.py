from src.core.utils.hashing import hash_password, verify_password
from src.core.database import db
from src.core.modelos import Usuario, Solicitud, Pedido, Entrega
from sqlalchemy import exists, select, update, func, or_
from src.core.servicios.servicio_personal import ServicioPersonal
from src.core.servicios.servicio_roles import servicio_roles
from src.core.modelos import TipoPersonalHospital
from src.core.modelos import Menu
from src.core.servicios.servicio_menu import ServicioMenu
from src.core.servicios.servicio_tipo_personal  import servicio_tipo_personal

# todo: revisar imports

# TODO: docstrings de funciones
# TODO: al momento de crear un jefe de servicio, hay que crear su tabla en personal -> Agregar fk (no conectar ids pq, la id de usuario podria ya existir en personal.) 
# TODO: implementar asociar a un sector (fijarse que no esté hecho)

CAMPOS_PERMITIDOS = {'correo_electronico', 'nombre', 'apellido', 'dni', 'contrasenia', 'sector_id', 'rol_id'}

FILTROS_PERMITIDOS = {
    'dni': lambda v: Usuario.dni == v,
    'nombre': lambda v: or_(Usuario.nombre.ilike(f"%{v}%"), Usuario.apellido.ilike(f"%{v}%")),
    'correo': lambda v: Usuario.correo_electronico.ilike(f"%{v}%"),
    'estado': lambda v: Usuario.bloqueado == (not v),  
    'rol_id': lambda v: Usuario.rol_id == v, 
    'sector_id': lambda v: Usuario.sector_id == v,
    'eliminado': lambda v: Usuario.borrado_logico == v,
    }

CAMPOS_ORDEN = {
    "id": (Usuario.id,),
    "correo": (Usuario.correo_electronico,Usuario.id),
    "apellido": (Usuario.apellido,Usuario.nombre),
    "fecha": (Usuario.created_at, Usuario.id)
}

JEFE_DE_SERVICIO = 'jefe de servicio'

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

    def obtener_usuarios_mail_sin_mayusculas(usuario_email:str) -> list[Usuario]:
    # devuelve los usuarios cuyo mail coincide sin distinguir mayusculas. Como mucho 2:
    # alcanza para saber si hay uno solo o esta repetido (la base no exige mails unicos)
        return db.session.scalars(
            select(Usuario).where(func.lower(Usuario.correo_electronico) == usuario_email.lower()).limit(2)
            ).all()

    def obtener_usuario_dni(dni:int) -> Usuario:
        # devuelve usuario con el dni recibido, None si no existe
            usuario = db.session.scalars(
                select(Usuario).where(Usuario.dni == dni)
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

    # TODO

    @classmethod
    def actualizar_usuario(cls,usuario_id:int, datos:dict) -> Usuario:
    # actualiza el usuario con la id y los datos recibidos y lo retorna
        usuario = db.session.get(Usuario,usuario_id)
        
        # filtro los datos para evitar la modificación de campos sensibles
        datos_filtrados = {k: v for k, v in datos.items() if k in CAMPOS_PERMITIDOS}
        
        if 'contrasenia' in datos_filtrados:
            datos_filtrados['contrasenia'] = hash_password(datos_filtrados['contrasenia'])

        # si cambio de rol, evalúo los casos donde voy desde / hacia JDS
        pasa_a_jds = False
        deja_de_ser_jds = False

        if datos_filtrados.get('rol_id') is not None:
            rol_actual = usuario.tipo_usuario.rol
            rol_nuevo = servicio_roles.obtener_rol(datos_filtrados.get('rol_id')).rol
            if rol_actual != rol_nuevo:
                if rol_actual.lower() == 'JEFE_DE_SERVICIO':
                    deja_de_ser_jds = True
                elif rol_nuevo.lower() == 'JEFE_DE_SERVICIO':
                    pasa_a_jds = True

        # actualizo usuario con los nuevos datos
        for k, v in datos_filtrados.items():
            setattr(usuario,k,v)

        if deja_de_ser_jds:
            # si no es JDS, elimino asociacion al sector
            #  deberia eliminar el perfil si existe? asumo que no, lo chequearan manualmente ellos
            usuario.sector_id = None

        if pasa_a_jds:
            # si es JDS, crear perfil en personal, si no existe
            cls.crear_perfil_personal(usuario)

        db.session.commit()
        return usuario

    @staticmethod
    def crear_perfil_personal(usuario:Usuario):
        datos = { 
            'nombre':usuario.nombre,
            'apellido':usuario.apellido,
            'dni':usuario.dni,
            'sector_id':usuario.sector_id,
            'id_tipo_personal': servicio_tipo_personal.get_tipo_nombre('Personal Fijo').id,
            'menu_id': ServicioMenu.get_menu_nombre('General').id,
            }
        # me fijo que no exista ya el perfil   
        if ServicioPersonal.get_personal_by_dni(datos.get('dni')) is None:
            # los datos ya estan validados: se validaron para modificar, y los nuevos son tomados de la bbdd
            ServicioPersonal.create_personal(**datos)

    @classmethod
    def crear_usuario(cls,datos:dict) -> Usuario:
    # crea un usuario con los datos recibidos y lo retorna
        # el doble asterisco desempaqueta los datos del dict y los convierte en atributos del modelo
        # cambio: al momento de crear un usuario no hace falta poner un sector
        # solo los jefes de servicio tienen sector
        datos['contrasenia'] = hash_password(datos['contrasenia'])

        usuario = Usuario(**datos)

        # si es JDS, creo su perfil como personal, si todavía no existe
        rol = servicio_roles.obtener_rol(datos['rol_id']).rol
        if(rol.lower() == JEFE_DE_SERVICIO):
            cls.crear_perfil_personal(usuario)

        db.session.add(usuario)
        db.session.commit()
        # retornarlo hace que sqlalchemy le asigne una id en la bd
        return usuario


    def eliminar_usuario(id_usuario):
    # elimina lógicamente el usuario recibido por id
        usuario = db.session.get(Usuario,id_usuario)
        # Habría que cambiar el mail para que pueda usarse en un nuevo usuario?
        usuario.borrado_logico = True
        usuario.correo_electronico = "#" + usuario.correo_electronico
        usuario.dni = -1*usuario.dni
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
  
    def obtener_usuarios_paginados(filtros:dict,sort_by:str,orden:str,pagina=1, por_pagina=25):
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
