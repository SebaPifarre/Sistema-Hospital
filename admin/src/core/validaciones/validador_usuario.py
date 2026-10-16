from src.core.servicios.servicio_usuarios import servicio_usuarios
from src.core.servicios.servicio_roles import servicio_roles
from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

# TODO: generar docstrings

CAMPOS_NECESARIOS = ['correo_electronico','nombre','apellido','dni','rol_id']
ADMIN = 'admin'

class validador_usuario:         
    def validar_id(id_usuario:int):
        if(not servicio_usuarios.existe_usuario_id(id_usuario)):
            raise NotFound(f"No existe el usuario con id {id_usuario}")

    def validar_mail_unico(mail:str,id_usuario:int=None):
        usuario = servicio_usuarios.obtener_usuario_mail(mail)
        if(usuario is not None and usuario.id != id_usuario):
            raise Conflict(f"Ya existe un usuario con el mail {mail}")

    def validar_dni_unico(dni:int,id_usuario:int=None):
            usuario = servicio_usuarios.obtener_usuario_dni(dni)
            if(usuario is not None and usuario.id != id_usuario):
                raise Conflict(f"Ya existe un usuario con el dni {dni}")

        
    def validar_no_admin(id_usuario:int):
        usuario = servicio_usuarios.obtener_usuario_id(id_usuario)
        # TODO : chequear si esta seedeado de la misma manera
        if(servicio_roles.obtener_rol(usuario.rol_id).rol.lower()==ADMIN):
            raise Conflict(f"El usuario {id_usuario} es administrador. No puede eliminarse")

    def validar_eliminar(id_usuario:int):
        if(servicio_usuarios.tiene_solicitudes(id_usuario) or servicio_usuarios.tiene_entregas(id_usuario) or servicio_usuarios.tiene_pedidos(id_usuario)):
             raise Conflict(f"El usuario tiene pedidos, solicitudes o entregas pendientes")
        
    def validar_campos(datos:dict,incluir_contrasenia:bool):
        errores=[]
        if any (not datos.get(campo) for campo in CAMPOS_NECESARIOS) or (incluir_contrasenia and not 'contrasenia' in datos):
            errores.append("error: todos los campos deben ser completados")
            raise UnprocessableEntity(errores)
        if '@' not in datos['correo_electronico']:
                    errores.append("Error: El correo debe contener al menos un '@'")
        if len(datos['nombre'])>100:
            errores.append("el campo nombre es demasiado largo") 
        if len(datos['correo_electronico'])>100:
            errores.append("el correo electronico es demasiado largo") 
        if  len(datos['apellido'])>100:
            errores.append("el campo apellido es demasiado largo")
        if  incluir_contrasenia and len(datos['contrasenia'])<8:
            errores.append("error: la contrasenia debe tener al menos 8 caracteres")
        if errores:
            raise UnprocessableEntity(errores)