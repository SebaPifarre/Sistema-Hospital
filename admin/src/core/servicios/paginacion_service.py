from src.core.modelos.configuracion.paginacion import Paginacion
from sqlalchemy import select, update
from src.core.database import db
import logging

logger = logging.getLogger(__name__)




class Paginacion_Service():

    def obtener_paginacion(delf):
        try: 
            paginacion= db.session.get(Paginacion,1)
            if not paginacion :
                raise ValueError("No existe configuracion para la paginacion ")
            return paginacion
        except ValueError as e:
            raise ValueError(str(e))
        except Exception as e:
            raise Exception(f"Error interno en la base de datos: {str(e)}")

    def actualizar_paginacion(self,datos:int):
        try:
            paginacion=db.session.get(Paginacion,1)
            if not paginacion:
                raise ValueError("No existe configuracion para la paginacion ")
            paginacion.elementos_por_pagina = datos
            db.session.commit()
            logger.info("Elementos por pagina actualizado a %s", datos)
        except ValueError as e:
            db.session.rollback()
            raise ValueError(str(e))
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Error interno en la base de datos: {str(e)}")
        
