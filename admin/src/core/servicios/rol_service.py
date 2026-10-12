from ..modelos import Rol
from ..database import db

def existe_rol(rol_id:int)->bool:
    # devuelve True si existe un rol la id recibida, False si no existe
    with db.session.begin():
        return db.session.get(Rol,rol_id) is not None

async def obtener_rol(rol_id:int)->Rol:
    # devuelve Rol con la id recibida, None si no existe
        with db.session.begin():
            return await db.session.get(Rol, rol_id)
    

from ..modelos import Rol, Permission, RolePermission
from ..database import db
from sqlalchemy import select
class  rol_service:
 @staticmethod
 def rol_tiene_permiso(rol_id: int, nombre_permiso: str) -> bool:
   try: 
     rol = db.session.get(Rol, rol_id)
     if not rol:
         return False
     stmt = (
        select(Permission)
        .join(RolePermission, Permission.id == RolePermission.permission_id)
        .where(
            RolePermission.rol_id == rol_id,
            Permission.rol == nombre_permiso  
        )
    )
     resultado = db.session.execute(stmt).first()
     return resultado is not None
                
   except Exception as e:
     raise Exception(f"error interno : {(e)}")
