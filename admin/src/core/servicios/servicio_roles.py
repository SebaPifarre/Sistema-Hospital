from src.core.modelos import Rol, Permission, RolePermission, Usuario
from sqlalchemy import select, func
from src.core.database import db

def existe_rol(rol_id:int)->bool:
    # devuelve True si existe un rol la id recibida, False si no existe
    with db.session.begin():
        return db.session.get(Rol,rol_id) is not None

async def obtener_rol(rol_id:int)->Rol:
    # devuelve Rol con la id recibida, None si no existe
        with db.session.begin():
            return await db.session.get(Rol, rol_id)
    
async def obtener_roles()->list:
    # devuelve Rol con la id recibida, None si no existe
    with db.session.begin():
        return await db.session.select(Rol).all()


class  servicio_roles:
 @staticmethod
 def rol_tiene_permisos(rol_id: int, nombres_permisos) -> bool:
   # True solo si el rol tiene todos los permisos pedidos (una sola consulta)
   nombres = set(nombres_permisos)
   try:
     stmt = (
        select(func.count(func.distinct(Permission.id)))
        .join(RolePermission, Permission.id == RolePermission.permission_id)
        .where(
            RolePermission.role_id == rol_id,
            Permission.rol.in_(nombres)
        )
    )
     return db.session.scalar(stmt) == len(nombres)
   except Exception as e:
     raise Exception(f"error interno : {(e)}")

 @staticmethod
 def obtener_usuario_si_es_jefe(usuario_id: int) -> Usuario | None:
    stmt = (
        select(Usuario)
        .join(Rol, Usuario.rol_id == Rol.id)
        .where(
            Usuario.id == usuario_id,
            Rol.rol == 'jefe de servicio' 
        )
    )
    usuario = db.session.execute(stmt).scalars().first()
    return usuario
