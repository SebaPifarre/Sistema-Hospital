from src.core.modelos import Rol, Permission, RolePermission, Usuario
from sqlalchemy import select, func
from src.core.database import db
import logging

logger = logger = logging.getLogger(__name__)
class  servicio_roles:
    """
    Servicio encargado de gestionar y consultar los roles y permisos 
    de los usuarios en el sistema.
    """
    @staticmethod
    def rol_tiene_permisos(rol_id: int, nombres_permisos) -> bool:
        """
        Verifica si un rol cuenta con todos los permisos especificados.

        Realiza una consulta optimizada para comprobar si el rol posee de forma 
        íntegra el conjunto de permisos provistos.

        Args:
            rol_id (int): Identificador del rol que se desea evaluar.
            nombres_permisos (iterable): Colección de nombres de permisos a verificar.

        Returns:
            bool: True si el rol posee todos los permisos solicitados, False en caso contrario.

        Raises:
            Exception: Si ocurre un error interno al consultar la base de datos.
        """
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
            resultado = db.session.scalar(stmt) == len(nombres)
            logger.info(f"Verificación de permisos para el rol ID {rol_id}: {'Aprobado' if resultado else 'Rechazado'}")
            return resultado
        except Exception as e:
            raise Exception(f"error interno : {(e)}")
  
    def existe_rol(rol_id:int)->bool:
        """
        Verifica si existe un rol registrado con el identificador recibido.

        Args:
            rol_id (int): Identificador del rol a buscar.

        Returns:
            bool: True si el rol existe en la base de datos, False si no existe.
        """
    # devuelve True si existe un rol la id recibida, False si no existe
        return db.session.get(Rol,rol_id) is not None

    def obtener_rol(rol_id:int)->Rol:
        """
        Recupera una instancia de rol según su identificador.

        Args:
            rol_id (int): Identificador del rol que se desea obtener.

        Returns:
            Rol | None: La instancia del modelo Rol si es encontrado, o None si no existe.
        """
        # devuelve Rol con la id recibida, None si no existe
        return db.session.get(Rol, rol_id)
        
    def obtener_roles()->list:
        """
        Obtiene el listado completo de todos los roles registrados, ordenados alfabéticamente.

        Returns:
            list[Rol]: Lista con todas las instancias de roles disponibles.
        """
        # devuelve todos los roles
        return db.session.scalars(select(Rol).order_by(Rol.rol)).all()



    @staticmethod
    def obtener_usuario_si_es_jefe(usuario_id: int) -> Usuario | None:
      """
        Verifica si un usuario posee el rol activo de jefe de servicio.

        Consulta los datos del usuario asegurando que se encuentre activo y asociado 
        a un rol válido correspondiente a 'jefe de servicio'.

        Args:
            usuario_id (int): Identificador del usuario que se desea verificar.

        Returns:
            Usuario | None: La instancia del usuario si cumple con la condición de jefe, 
            o None en caso contrario.
        """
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
      if usuario:
            logger.info(f"Usuario ID {usuario_id} validado correctamente como Jefe de Servicio.")
      else:
            logger.warning(f"Usuario ID {usuario_id}  no posee el rol.")
      return usuario


