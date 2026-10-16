from src.core.modelos import Rol, Permission, RolePermission, Usuario
from sqlalchemy import select, func
from src.core.database import db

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
  
    def existe_rol(rol_id:int)->bool:
    # devuelve True si existe un rol la id recibida, False si no existe
        return db.session.get(Rol,rol_id) is not None

    def obtener_rol(rol_id:int)->Rol:
        # devuelve Rol con la id recibida, None si no existe
        return db.session.get(Rol, rol_id)
        
    def obtener_roles()->list:
        # devuelve todos los roles
        return db.session.scalars(select(Rol).order_by(Rol.rol)).all()



    @staticmethod
    def obtener_usuario_si_es_jefe(usuario_id: int) -> Usuario | None:
      stmt = (
        select(Usuario)
        .join(Rol, Usuario.rol_id == Rol.id)
        .where(
            Usuario.id == usuario_id,
            func.lower(Rol.rol) == 'jefe de servicio',
            Usuario.borrado_logico==False,
            Rol.borrado_logico==False 
        )
    )
      usuario = db.session.execute(stmt).scalars().first()
      return usuario


