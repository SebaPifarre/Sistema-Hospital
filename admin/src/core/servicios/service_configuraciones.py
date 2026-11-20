from src.core.modelos.configuracion.paginacion import Paginacion
from src.core.modelos.configuracion.mantenimiento import Mantenimiento
from src.core.modelos.configuracion.horarios_comidas import HorariosComidas
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from sqlalchemy import select, update, Time
from datetime import time, datetime, timedelta
from zoneinfo import ZoneInfo
from src.core.database import db
import logging

logger = logger = logging.getLogger(__name__)

class ConfiguracionesService:

     def obtener_paginacion(self):
            """
            Obtiene el registro de configuración de paginación (ID 1).

            Returns:
                Paginacion: Registro con el límite de elementos por página.

            Raises:
                ValueError: Si no existe el registro de configuración.
                Exception: Si ocurre un error al consultar la base de datos.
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
            Actualiza el límite de elementos por página y confirma la transacción.

            Args:
                datos (int): Nuevo valor para `elementos_por_pagina`.

            Raises:
                ValueError: Si no existe el registro de configuración.
                Exception: Si falla la escritura; se revierte la transacción.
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
             Obtiene el registro de configuración de mantenimiento (ID 1).

             Returns:
                 Mantenimiento: Registro con el estado, mensaje y horario de corte.

             Raises:
                 ValueError: Si no existe el registro de configuración.
                 Exception: Si ocurre un error al consultar la base de datos.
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
         Actualiza el mantenimiento, el horario de corte y los horarios de comidas.

         Args:
             mensaje (str): Mensaje de mantenimiento; no puede superar 255 caracteres.
             actividad (bool): Indica si el modo mantenimiento queda activo.
             horario_corte (time): Hora de corte para los pedidos.
             horarios_comidas (dict): Mapa de ID de comida a diccionarios con
                 `horario_inicio` y `horario_fin`. Debe existir un registro de
                 horario para cada ID enviado.

         Returns:
             None: Confirma los cambios en una única transacción.

         Raises:
             ValueError: Si no existe la configuración, el mensaje excede el
                 máximo o falta el registro de horario de alguna comida enviada.
             Exception: Si falla la escritura; se revierte la transacción.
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
          """Indica si la hora local actual aún no superó el horario de corte configurado.

          Returns:
              bool: `True` si la hora actual es menor o igual al corte; `False` si
              ya pasó.

          Raises:
              Exception: Si no existe la configuración o falla la consulta.
          """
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
          """Lista los horarios configurados de las comidas, ordenados por ID.

          Returns:
              list[dict]: Cada elemento tiene `id`, `nombre`, `horario_inicio` y
              `horario_fin`; las horas se representan como `HH:MM`.

          Raises:
              Exception: Si falla la consulta a la base de datos.
          """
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

     def en_horario_de_corte(self, fecha_pedido: datetime):
         """Indica si un pedido está dentro del plazo según la fecha de retiro.

         El horario de corte solo se aplica a pedidos para mañana, comparando la
         hora actual de `America/Argentina/Buenos_Aires` con la hora configurada.
         Para cualquier otra fecha devuelve `True`.

         Args:
             fecha_pedido (datetime): Fecha y hora del retiro del pedido.

         Returns:
             bool: `True` si todavía está dentro del plazo o el pedido no es para
             mañana; `False` si ya pasó el corte para pedidos de mañana.

         Raises:
             ValueError: Si no existe el registro de configuración.
         """
         config = db.session.get(Mantenimiento, 1)
         if (not config):
              raise ValueError("No se encontro ninguna configuracion en el sistema")
         ahora = datetime.now(ZoneInfo("America/Argentina/Buenos_Aires"))
         mañana = (ahora + timedelta(days=1)).date()
         if (fecha_pedido.date() == mañana):
              return ahora.time() <= config.horario_corte_pedido
         return True;
        


     
