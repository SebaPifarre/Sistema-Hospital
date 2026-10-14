from src.core.servicios.servicio_roles import servicio_roles

class validador_rol:
    def validar_rol(rol_id:int):
        if(not rol_id is None and not servicio_roles.existe_rol(rol_id)):
            raise KeyError(f"No existe el rol con id {rol_id}")