from src.core.modelos.configuracion.mantenimiento import Mantenimiento
from sqlalchemy import select, update
from src.core.database import db


class Mantenimiento_Service():

    def obtener_config(self):
        try:
            config = db.session.get(Mantenimiento, 1)
            if (not config):
                raise ValueError("NNo se encontro ninguna configuracion en el sistema")
            return config
        except ValueError as e:
            raise ValueError(str(e))
        except Exception as e:
            raise Exception(f"Error interno en la base de datos: {str(e)}")

    def actualizar_config(self,mensaje: str, actividad: bool):
        try:
            config = db.session.get(Mantenimiento, 1)
            if (not config):
             raise ValueError("No se encontro ninguna configuracion en el sistema")
            if  mensaje and len(mensaje) > 255:
             raise ValueError("El mensaje ingresado es demasiado largo")
            config.mantenimiento_activo = actividad 
            config.mensaje_mantenimiento = mensaje           
            db.session.commit()
        except ValueError as e:
           db.session.rollback()
           raise ValueError(str(e))
        except Exception as e:
           db.session.rollback()
           raise Exception(f"Error interno en la base de datos: {str(e)}")
