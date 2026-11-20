from src.core.modelos.configuracion.paginacion import Paginacion
from src.core.modelos.configuracion.mantenimiento import Mantenimiento
from src.core.modelos.configuracion.horarios_comidas import HorariosComidas
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from sqlalchemy import select, update, Time
from datetime import date, time, datetime, timedelta
from zoneinfo import ZoneInfo
from src.core.database import db
import logging

logger = logger = logging.getLogger(__name__)

class ConfiguracionesService:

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
                     raise ValueError("No se encontro ninguna configuracion en el sistema")
                 return config
             except ValueError as e:
                 raise ValueError(str(e))
             except Exception as e:
                 logger.exception("Error leyendo la configuracion de mantenimiento")
                 raise Exception(f"Error interno en la base de datos: {str(e)}")
     
     def actualizar_config(self,mensaje: str, actividad: bool, horario_corte: time, horarios_comidas: dict):
         """
         Actualiza los parámetros del modo mantenimiento en el sistema.
     
         Modifica el estado de activación del mantenimiento y el mensaje informativo 
         asociado, validando previamente que el mensaje no supere la longitud permitida.
     
         Args:
         mensaje (str): Mensaje descriptivo que se mostrará durante el mantenimiento.
         actividad (bool): Estado de activación del mantenimiento 
         horario_corte (time): Horario de corte para los pedidos.
         horarios_comidas (dict): Diccionario con los horarios de las comidas.
     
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
             config.horario_corte_pedido = horario_corte    
             for id_comida, horario in horarios_comidas.items():
                  registro = db.session.query(HorariosComidas).filter_by(
                  id_comida=id_comida).first()
                  if registro is None:
                     raise ValueError(f"No existe un horario para la comida {id_comida}")
                  registro.horario_inicio = horario["horario_inicio"]
                  registro.horario_fin = horario["horario_fin"]
             db.session.commit()
             logger.info("Modo mantenimiento %s", "activado" if actividad else "desactivado")
         except ValueError as e:
             db.session.rollback()
             raise ValueError(str(e))
         except Exception as e:
             db.session.rollback()
             logger.exception("Error guardando la configuracion de mantenimiento")
             raise Exception(f"Error interno en la base de datos: {str(e)}")
     
     def dentro_de_horario_corte(self):
          try:
                config=db.session.get(Mantenimiento,1)
                if not config:
                     logger.warning("no existe la configuracion de mantenimiento")
                     raise Exception("no existe la configuracion consultada")
                hora_actual= datetime.now().time()
                if config.horario_corte_pedido >= hora_actual:
                     return True
                return False
          except Exception as e:
               raise Exception(f"Error interno en la base de datos: {str(e)}")

     def obtener_horarios_comidas(self):
          try:
                consulta = (select(TipoDeComida.id,TipoDeComida.tipo,HorariosComidas.horario_inicio,HorariosComidas.horario_fin).join(HorariosComidas,TipoDeComida.id == HorariosComidas.id_comida).order_by(TipoDeComida.id))
                resultados = db.session.execute(consulta).all()
                return [{
                 "id": id_comida,
                 "nombre": nombre,
                 "horario_inicio": horario_inicio.strftime("%H:%M"),
                 "horario_fin": horario_fin.strftime("%H:%M")
                }
             for id_comida, nombre, horario_inicio, horario_fin in resultados
                    ]
          except Exception as e:
               raise Exception(f"Error interno en la base de datos: {str(e)}")

     def en_horario_de_corte(self, fecha_pedido: date):
         config = db.session.get(Mantenimiento, 1)
         if (not config):
              raise ValueError("No se encontro ninguna configuracion en el sistema")
         ahora = datetime.now(ZoneInfo("America/Argentina/Buenos_Aires"))
         fecha_corte = fecha_pedido - timedelta(days=1)

         momento_corte = datetime.combine(fecha_corte, config.horario_corte_pedido, tzinfo=ZoneInfo("America/Argentina/Buenos_Aires"))

         return ahora <= momento_corte
         
        


     
