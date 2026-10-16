from src.core.modelos.configuracion.mantenimiento import Mantenimiento
from sqlalchemy import select, update
from src.core.database import db
import logging

logger = logging.getLogger(__name__)


class Mantenimiento_Service():
    """
    Servicio encargado de gestionar y actualizar la configuración 
    del modo mantenimiento del sistema.
    """
    def obtener_config(self):
        """
        Recupera la configuración actual de mantenimiento del sistema.

        Consulta el registro de configuración de mantenimiento almacenado 
        en la base de datos (con ID = 1).

        Returns:
            Mantenimiento: Instancia del modelo de configuración de mantenimiento.

        Raises:
            ValueError: Si no se encuentra ninguna configuración registrada en el sistema.
            Exception: Si ocurre un error interno durante la lectura en la base de datos.
        """
        try:
            config = db.session.get(Mantenimiento, 1)
            if (not config):
                raise ValueError("NNo se encontro ninguna configuracion en el sistema")
            return config
        except ValueError as e:
            raise ValueError(str(e))
        except Exception as e:
            logger.exception("Error leyendo la configuracion de mantenimiento")
            raise Exception(f"Error interno en la base de datos: {str(e)}")

    def actualizar_config(self,mensaje: str, actividad: bool):
        """
        Actualiza los parámetros del modo mantenimiento en el sistema.

        Modifica el estado de activación del mantenimiento y el mensaje informativo 
        asociado, validando previamente que el mensaje no supere la longitud permitida.

        Args:
            mensaje (str): Mensaje descriptivo que se mostrará durante el mantenimiento.
            actividad (bool): Estado de activación del mantenimiento 

        Raises:
            ValueError: Si no se encuentra la configuración o si el mensaje excede los 255 caracteres.
            Exception: Si ocurre un error inesperado al realizar la operación, aplicando rollback.
        """
        try:
            config = db.session.get(Mantenimiento, 1)
            if (not config):
             raise ValueError("No se encontro ninguna configuracion en el sistema")
            if  mensaje and len(mensaje) > 255:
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
