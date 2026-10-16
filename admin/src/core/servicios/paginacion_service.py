from src.core.modelos.configuracion.paginacion import Paginacion
from sqlalchemy import select, update
from src.core.database import db




class Paginacion_Service():
    """
    Servicio encargado de gestionar y consultar la configuración 
    de paginación predeterminada del sistema.
    """

    def obtener_paginacion(self):
        """
        Recupera la cantidad máxima de elementos por página configurada en el sistema.

        Consulta el registro de configuración de paginación almacenado 
        en la base de datos (con ID = 1) para obtener el límite de elementos por página.

        Args:
            self: Instancia actual de la clase (`self`).

        Returns:
            int: Cantidad de elementos por página configurados.

        Raises:
            ValueError: Si no se encuentra ninguna configuración de paginación registrada.
            Exception: Si ocurre un error interno durante la lectura en la base de datos.
        """
        try: 
            paginacion= db.session.get(Paginacion,1)
            if not paginacion :
                raise ValueError("No existe configuracion para la paginacion ")
            return paginacion.elementos_por_pagina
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
                raise ValueError("No existe configuracion para la paginacion ")
            paginacion.elementos_por_pagina = datos
            db.session.commit()
        except ValueError as e:
            db.session.rollback()
            raise ValueError(str(e))
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Error interno en la base de datos: {str(e)}")
        
