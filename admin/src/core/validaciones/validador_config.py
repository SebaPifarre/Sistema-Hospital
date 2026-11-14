from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.servicio_sectores import ServicioSector
from werkzeug.exceptions import Conflict, BadRequest
from datetime import datetime, time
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

def validar_horarios_comidas(horarios_comidas, ids_validos):
    """
    Valida que los horarios de las comidas sean correctos.

    Retorna una lista con los errores encontrados.
    Si la lista está vacía, los horarios son válidos.
    """

    if set(horarios_comidas.keys()) != set(ids_validos):
        raise ValueError("Los horarios recibidos no corresponden a las comidas existentes.")

    rangos = []

    for id_comida, horario in horarios_comidas.items():

        hora_inicio = horario.get("horario_inicio")
        hora_fin = horario.get("horario_fin")
        nombre = horario.get("nombre")
        id_comida = horario.get("id")

        # 2. Verificar que las horas no estén vacías
        if not hora_inicio or not hora_fin:
            raise ValueError(f"Faltan horas para la comida {nombre}.")

        # 3. Verificar el formato de las horas
        try:
            inicio = datetime.strptime(hora_inicio, "%H:%M").time()
            fin = datetime.strptime(hora_fin, "%H:%M").time()
        except ValueError:
            raise ValueError(f"El formato horario de la comida {nombre} es inválido.")

        # 4. Verificar que el inicio sea anterior al fin
        if inicio >= fin:
            raise ValueError(
                f"La hora de inicio debe ser anterior a la hora de fin "
                f"en la comida {nombre}."
            )

        rangos.append((inicio, fin, nombre, id_comida))

    # 5. Verificar que no existan horarios superpuestos
    rangos.sort(key=lambda rango: rango[0])

    for i in range(len(rangos) - 1):
        inicio_actual, fin_actual, id_actual = rangos[i]
        inicio_siguiente, fin_siguiente, id_siguiente = rangos[i + 1]

        if fin_actual > inicio_siguiente:
            raise ValueError(
                f"Los horarios de las comidas {id_actual} y "
                f"{id_siguiente} se superponen."
            )

def validar_hora_cierre(hora_cierre):
    """
    Valida que la hora de cierre sea correcta.

    Verifica que la hora de cierre no esté vacía, tenga el formato correcto y 
    sea una hora válida.

    Args:
        hora_cierre (str): Hora de cierre a validar en formato "HH:MM".

    Raises:
        ValueError: Si la hora de cierre está vacía, tiene un formato incorrecto o no es válida.
    """
    if not hora_cierre:
         raise ValueError("La hora de cierre no puede estar vacía.")
    try:
        limite = time(21,00)
        minimo= time(14,00) 
        horario_corte = time(int(hora_cierre.split(":")[0]), int(hora_cierre.split(":")[1]))   
    except ValueError:
        raise ValueError("El formato de la hora de cierre es inválido. Debe ser HH:MM.")
    if horario_corte > limite:
        raise ValueError("La hora de cierre no puede ser despues de las 21:00")
    if horario_corte < minimo:
        raise ValueError("Lahora de cierre no puede se antes de las 14:00")
