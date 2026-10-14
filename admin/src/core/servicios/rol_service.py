from ..modelos import Rol, Permission, RolePermission
from ..database import db
from sqlalchemy import select, func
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
            RolePermission.role_id == rol_id,
            Permission.rol == nombre_permiso  
        )
    )
     resultado = db.session.execute(stmt).first()
     return resultado is not None
                
   except Exception as e:
     raise Exception(f"error interno : {(e)}")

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
