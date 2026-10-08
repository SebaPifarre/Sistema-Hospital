from ..modelos import Usuario, Rol
from ..database import db
from werkzeug.security import generate_password_hash

class usuario_servicio:
    def obtener_usuarios_paginados(self, page: int, sort_by: str, order: str):
        query = Usuario.query
        
        # Lógica de ordenamiento
        if sort_by == 'fecha_creacion':
            if order == 'desc':
                query = query.order_by(Usuario.created_at.desc())
            else:
                query = query.order_by(Usuario.created_at.asc())
        else:
            if order == 'desc':
                query = query.order_by(Usuario.name.desc())
            else:
                query = query.order_by(Usuario.name.asc())
        try:        
        # Paginación estricta de 25 registros
            return query.paginate(page=page, per_page=25, error_out=False)
        except Exception as e:
            raise Exception(f"Error al obtener los usuarios: {str(e)}")

    def existe_mail(self, correo_electronico:str):
        return Usuario.query.filter_by(correo_electronico=correo_electronico).first() is not None

    def crear_usuario(self, usuario:Usuario):
        try:
             password_hash = generate_password_hash(usuario['contrasenia'])
        
             nuevo_usuario = Usuario(
                correo_electronico=usuario['correo_electronico'],
                dni=usuario['dni'],
                nombre=usuario['nombre'],
                apellido=usuario['apellido'],
                contrasenia=password_hash,
                activo=usuario['activo'],
                rol_id=usuario['role_id'],
                # Si viene vacío del formulario, guardamos None (Null)
                sector_id=usuario['sector_id'] if usuario.get('sector_id') else None 
             )
             prueba = self.existe_mail(nuevo_usuario.correo_electronico)
             if (prueba):
                 raise ValueError("El correo electronico ya fue registrado.")
             rol_selec= self.obtener_rol(nuevo_usuario.rol_id)
             if ( rol_selec and rol_selec.rol == 'jefe de servicio' and not nuevo_usuario.sector_id):
                 raise ValueError("debe seleccionar un sector obligatoriamente para el rol jefe de servicio")
             db.session.add(nuevo_usuario)
             db.session.commit()
        except ValueError as e:
             db.session.rollback()
             raise ValueError(str(e))
        except Exception as e:
             db.session.rollback()
             raise Exception(f"error en la base de datos al crear el usuario: {str(e)}")

    def obtener_rol (self, rol:int):
      return  db.session.get(Rol, rol)

    def obtener_usuario_id(self, usuario_id:int):
        usuario= Usuario.query.get(usuario_id)
        if not usuario:
         raise ValueError(f"no existe el usuario")
        else:
         return usuario

    def obtener_usuario_mail(self, usuario_email:str):
        usuario= Usuario.query.filter_by(correo_electronico = usuario_email).first()
        return usuario

    def actualizar_usuario(self, usuario_id:int, datos):
        try:
            usuario=self.obtener_usuario_id(usuario_id)
            if not usuario:
                raise ValueError(f"no existe el usuario que se desea modificar")
            if 'nombre' in datos:
                usuario.nombre = datos['nombre']
                
            if 'apellido' in datos:
                usuario.apellido = datos['apellido']
                
            if 'dni' in datos:
                usuario.dni = datos['dni']
                
            if 'correo_electronico' in datos:
                usuario.correo_electronico = datos['correo_electronico']
                
            if 'contrasenia' in datos and datos['contrasenia']:
                usuario.contrasenia = generate_password_hash(datos['contrasenia'])
                
            if 'activo' in datos:
                usuario.activo = datos['activo']
                
            if 'role_id' in datos:
                usuario.role_id = datos['role_id']
                
            if 'sector_id' in datos:
                usuario.sector_id = datos['sector_id'] if datos['sector_id'] else None
            user= self.obtener_usuario_mail(usuario.correo_electronico)
            if (user and user.id != usuario_id):
                raise ValueError("el correo electronico ya esta registrado")
            user_rol=self.obtener_rol(usuario.rol_id)
            if (user_rol and user-rol.rol == "jefe de sector" and not usuario.sector_id):
                raise ValueError("un jefe de sector debe tener un sector asignado obligatoriamente")
            db.session.commit()
        except ValueError as e:
            db.session.rollback()
            raise ValueError(str(e))
        except Exception as e:
             db.session.rollback()
             raise Exception(f"error al modificar el usuario  {str(e)}") 

    def bloquear_usuario(self, usuario_id:int):
        try:
            usuario=self.obtener_usuario_id(usuario_id)
            if not usuario:
                raise ValueError(f"no existe el uduario que se desea bloquear")
            rol= self.obtener_rol(usuario.role_id)
            if rol and rol.rol == 'admin':
                raise ValueError("no se puede bloquear un usuario administrador")
            usuario.activo=False
            db.session.commit()
        except ValueError as e:
             db.session.rollback()
             raise ValueError(str(e))
        except Exception as e:
             db.session.rollback()
             raise Exception(f"error al bloquear usuario {str(e)}")



        