from src.core.servicios.rol_service import rol_service

class validador_rol:
    def validar_rol(rol_id:int):
        if(not rol_id is None and not rol_service.existe_rol(rol_id)):
            raise KeyError(f"No existe el rol con id {rol_id}")