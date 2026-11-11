from src.core.modelos.configuracion.paginacion import Paginacion
from sqlalchemy import select, update
from src.core.database import db
import logging

logger = logging.getLogger(__name__)

class Paginacion_Service():
    """
    Servicio encargado de gestionar y consultar la configuración 
    de paginación predeterminada del sistema.
    """

    def obtener_paginacion(self):
        """
        Recupera la paginacion configurada en el sistema.

        Consulta el registro de configuración de paginación almacenado 
        en la base de datos (con ID = 1) para obtener el límite de elementos por página.

        Args:
            self: Instancia actual de la clase (`self`).

        Returns:
            paginacion.

        Raises:
            ValueError: Si no se encuentra ninguna configuración de paginación registrada.
            Exception: Si ocurre un error interno durante la lectura en la base de datos.
        """
        try: 
            paginacion= db.session.get(Paginacion,1)
            if not paginacion :
                logger.warning("Intento de recuperar configuración de paginación fallido: No existe el registro con ID 1.")
                raise ValueError("No existe configuracion para la paginacion ")
            logger.info("Configuración de paginación obtenida exitosamente.")
            return paginacion
        except ValueError as e:
            raise ValueError(str(e))
        except Exception as e:
            raise Exception(f"Error interno en la base de datos: {str(e)}")

    def actualizar_paginacion(self,datos:int):
        """
        Actualiza el límite de elementos por página en la configuración del sistema.

        Modifica el registro único de configuración de paginación con el nuevo
        valor de elementos por página provisto.

        Args:
            datos (int): Nueva cantidad de elementos por página.

        Raises:
            ValueError: Si no se encuentra la configuración de paginación existente.
            Exception: Si ocurre un error inesperado al realizar la operación, aplicando rollback.
        """
        try:
            paginacion=db.session.get(Paginacion,1)
            if not paginacion:
                logger.warning("Intento de actualizar paginación fallido: No existe configuración con ID 1.")
                raise ValueError("No existe configuracion para la paginacion ")
            valor_anterior = paginacion.elementos_por_pagina
            paginacion.elementos_por_pagina = datos
            db.session.commit()
            logger.info(f"Configuración de paginación actualizada exitosamente. Elementos por página modificados de {valor_anterior} a {datos}.")
        except ValueError as e:
            db.session.rollback()
            raise ValueError(str(e))
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error interno al actualizar la configuración de paginación: {str(e)}")
            raise Exception(f"Error interno en la base de datos: {str(e)}")

        
