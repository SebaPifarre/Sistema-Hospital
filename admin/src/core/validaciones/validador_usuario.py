from src.core.servicios.servicio_usuarios import servicio_usuarios

# TODO : chequear que excepciones usar
# TODO: generar docstrings

class validador_usuario:
    def validar_id(id_usuario:int):
        if(not servicio_usuarios.existe_id(id_usuario)):
            raise KeyError(f"No existe el usuario con id {id_usuario}")

    def validar_mail_unico(id_usuario:int,mail:str):
        usuario = servicio_usuarios.obtener_usuario_mail
        if(usuario is not None and usuario.id != id_usuario):
            raise ValueError(f"Ya existe un usuario con el mail {mail}")

    def validar_no_admin(self, id_usuario:int):
        self.validar_id(id_usuario)
        usuario = servicio_usuarios.obtener_usuario_id(id_usuario)
        # TODO : chequear si esta seedeado de la misma manera
        if(servicio_usuarios.obtener_rol(usuario.rol_id)=="admin"):
            raise PermissionError(f"El usuario {id_usuario} es administrador")

    def validar_eliminar(self, id_usuario:int):
        self.validar_id(id_usuario)
        if(servicio_usuarios.tiene_solicitudes(id_usuario) or servicio_usuarios.tiene_entregas(id_usuario) or servicio_usuarios.tiene_pedidos(id_usuario)):
             raise ValueError(f"El usuario tiene pedidos, solicitudes o entregas pendientes")
        
    def validar_campos(datos:dict,incluir_contrasenia:bool):
        errores=[]
        if any (not campo in datos for campo in ['correo_electronico','nombre','apellido','dni','role_id']) or (incluir_contrasenia and not 'contrasenia' in datos):
            errores.append("error: todos los campos deben ser completados")
       # if not datos['correo_electronico'] or not datos['nombre'] or not datos['apellido'] or not datos['dni'] or not datos['role_id'] or (incluir_contrasenia and not datos['contrasenia']):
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
            raise ValueError(errores)