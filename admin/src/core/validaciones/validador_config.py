from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.servicio_sectores import ServicioSector
from werkzeug.exceptions import Conflict, BadRequest

def validar_mensaje(mensaje :str):
    """
    Valida que el mensaje ingresado no se encuentre vacío y cumpla con la longitud máxima permitida.

    Verifica que el texto provisto no sea nulo, no esté compuesto únicamente por 
    espacios en blanco y no exceda los 255 caracteres.

    Args:
        mensaje (str): Texto del mensaje que se desea validar.

    Raises:
        ValueError: Si el mensaje está vacío, es nulo, solo contiene espacios o supera los 255 caracteres.
    """
    if not mensaje or mensaje.strip() == "":
        raise ValueError("El mensaje no puede estar vacío")
    if len(mensaje) > 255:
        raise ValueError("el mensaje es demasiado largo")

def validar_cantidad_pag(paginacion:int):
    """
    Valida que el valor de paginación se encuentre dentro de un rango permitido.

    Verifica que la cantidad de elementos por página sea estrictamente mayor a cero 
    y no supere el límite máximo establecido de 100 elementos.

    Args:
        paginacion (int): Número de elementos por página a validar.

    Raises:
        ValueError: Si el valor de paginación es menor o igual a 0, o mayor a 100.
    """
    if paginacion <= 0 :
        raise ValueError("la paginacion debe ser mayor a 0")
    if paginacion > 100 :
            raise ValueError("la paginacion dpuede ser como maximo 100")
    