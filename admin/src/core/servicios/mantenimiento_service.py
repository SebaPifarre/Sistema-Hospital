from src.core.modelos.configuracion.mantenimiento import Mantenimiento
from sqlalchemy import select, update
from src.core.database import db
import logging

logger = logging.getLogger(__name__)


class Mantenimiento_Service():

    def obtener_config(self):
        try:
            config = db.session.get(Mantenimiento, 1)
            if (not config):
                logger.warning("No hay configuracion de mantenimiento cargada en la base de datos")
                raise ValueError("NNo se encontro ninguna configuracion en el sistema")
            return config
        except ValueError as e:
            raise ValueError(str(e))
        except Exception as e:
            logger.exception("Error leyendo la configuracion de mantenimiento")
            raise Exception(f"Error interno en la base de datos: {str(e)}")

    def actualizar_config(self,mensaje: str, actividad: bool):
        try:
            config = db.session.get(Mantenimiento, 1)
            if (not config):
             raise ValueError("No se encontro ninguna configuracion en el sistema")
            if  mensaje and len(mensaje) > 255:
             logger.warning("Mensaje de mantenimiento rechazado: tiene %d caracteres y el maximo es 255", len(mensaje))
             raise ValueError("El mensaje ingresado es demasiado largo")
            config.mantenimiento_activo = actividad 
            config.mensaje_mantenimiento = mensaje           
            db.session.commit()
            logger.info("Modo mantenimiento %s", "activado" if actividad else "desactivado")
        except ValueError as e:
           db.session.rollback()
           raise ValueError(str(e))
        except Exception as e:
           db.session.rollback()
           logger.exception("Error guardando la configuracion de mantenimiento")
           raise Exception(f"Error interno en la base de datos: {str(e)}")
