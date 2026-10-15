import logging
import os
import sys

# Logs simples por la salida estandar (la que lee el servidor). Cada linea lleva su nivel en la forma level=INFO, que es
# lo que Grafana usa para detectar el nivel y colorear. El color de terminal solo se activa con LOG_COLOR=1
# (en un servidor sin terminal se veria como texto raro)
#
# Uso en cualquier archivo:
#   import logging
#   logger = logging.getLogger(__name__)
#   logger.info("Mantenimiento activado")

COLORES = {
    "DEBUG": "\033[90m",        # gris
    "INFO": "\033[32m",         # verde
    "WARNING": "\033[33m",      # amarillo
    "ERROR": "\033[31m",        # rojo
    "CRITICAL": "\033[1;31m",   # rojo fuerte
}
SIN_COLOR = "\033[0m"


class FormatoLog(logging.Formatter):
    def __init__(self, con_color):
        super().__init__('%(asctime)s level=%(levelname)s logger=%(name)s msg="%(message)s"', "%Y-%m-%d %H:%M:%S")
        self.con_color = con_color

    def format(self, record):
        record.msg = record.getMessage().replace('"', "'")    # las comillas del mensaje romperian el formato clave=valor
        record.args = ()
        linea = super().format(record)
        return f"{COLORES.get(record.levelname, '')}{linea}{SIN_COLOR}" if self.con_color else linea


def configurar_logs():
    # todo lo que se loguee desde src.* (incluido app.logger de Flask) sale con este formato; LOG_LEVEL cambia el nivel
    logger = logging.getLogger("src")
    logger.setLevel(os.environ.get("LOG_LEVEL", "INFO").upper())
    logger.propagate = False
    if not logger.handlers:    # para que no se repita cada linea si se llama mas de una vez
        salida = logging.StreamHandler(sys.stdout)
        salida.setFormatter(FormatoLog(os.environ.get("LOG_COLOR") == "1"))
        logger.addHandler(salida)
