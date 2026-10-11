from src.core.servicios.servicio_usuarios import servicio_usuarios

# TODO : chequear que excepciones usar
class validador_usuario:
    def validar_id(id_usuario:int):
        if(not servicio_usuarios.existe_id(id_usuario)):
        raise KeyError(f"No existe el usuario con id {id_usuario}")

    def validar_mail_unico(mail:str):
        if(servicio_usuarios.existe_usuario_mail(mail)):
            raise ValueError(f"Ya existe un usuario con el mail {mail}")

    def validar_no_admin(self, id_usuario:int):
        self.validar_id(id_usuario)
        usuario = servicio_usuarios.obtener_usuario_id(id_usuario)
        # TODO : chequear si esta seedeado de la misma manera
        if(usuario.rol_id=="admin"):
            raise PermissionError(f"El usuario {id_usuario} es administrador")

    def validar_eliminar(self, id_usuario:int):
        self.validar_id(id_usuario)
        usuario = servicio_usuarios.obtener_usuario_id(id_usuario)

    def validar_campos(datos):
        errores=[]
        if '@' not in datos['correo_electronico']:
            errores.append("Error: El correo debe contener al menos un '@'")
        if not datos['nombre'] or not datos['apellido'] or not datos['dni'] or not datos['role_id']:
            errores.append("error: todos los campos deben ser completados")
        if len(datos['nombre'])>100:
            errores.append("el campo nombre es demasiado largo") 
        if len(datos['correo_electronico'])>100:
            errores.append("el correo electronico es demasiado largo") 
        if  len(datos['apellido'])>100:
            errores.append("el campo apellido es demasiado largo")
        if not datos['contrasenia'] or len(datos['contrasenia'])<8:
            errores.append("error: la contrasenia debe tener al menos 8 caracteres")
        if errores:
            raise ValueError(errores)

    def validar_act(datos):
        errores=[]
        if '@' not in datos['correo_electronico']:
            errores.append("Error: El correo debe contener al menos un '@'")
        if not datos['nombre'] or not datos['apellido'] or not datos['dni'] or not datos['role_id']:
            errores.append("error: todos los campos deben ser completados")
        if len(datos['nombre'])>100:
            errores.append("el campo nombre es demasiado largo") 
        if len(datos['correo_electronico'])>100:
            errores.append("el correo electronico es demasiado largo") 
        if  len(datos['apellido'])>100:
            errores.append("el campo apellido es demasiado largo")
        if errores:
            raise ValueError(errores)   