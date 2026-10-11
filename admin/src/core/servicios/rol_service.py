from ..modelos import Rol
from ..database import db

def existe_rol(rol_id:int)->bool:
    rol = db.session.get(Rol,rol_id)
    if Rol is None:
        return False
    return True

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
