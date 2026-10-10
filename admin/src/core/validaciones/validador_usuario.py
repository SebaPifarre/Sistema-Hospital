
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