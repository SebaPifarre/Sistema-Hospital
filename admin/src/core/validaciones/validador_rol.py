from src.core.servicios.servicio_roles import servicio_roles

class validador_rol:
    """
    Validador encargado de verificar la existencia y validez 
    de los roles dentro del sistema.
    """
    def validar_rol(rol_id:int):
        """
        Valida que un rol exista en la base de datos a partir de su identificador.

        Comprueba si el identificador provisto no es nulo y si se encuentra registrado 
        en el sistema mediante el servicio de roles. En caso contrario, interrumpe 
        la ejecución lanzando una excepción.

        Args:
            rol_id (int | None): Identificador del rol que se desea validar.

        Raises:
            KeyError: Si se provee un identificador de rol y este no existe en la base de datos.
        """
        if(not rol_id is None and not servicio_roles.existe_rol(rol_id)):
            raise KeyError(f"No existe el rol con id {rol_id}")