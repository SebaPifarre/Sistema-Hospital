from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.servicio_sectores import ServicioSector
from werkzeug.exceptions import Conflict, BadRequest
from datetime import datetime, time
def validar_mensaje(mensaje :str):
    """
    Comprueba que el mensaje no esté vacío ni supere los 255 caracteres.

    Args:
        mensaje (str): Texto que se validará. Los espacios exteriores no se
            eliminan; se usan para detectar si el mensaje contiene solo espacios.

    Returns:
        None: No devuelve valor si el mensaje es válido.

    Raises:
        ValueError: Si el mensaje es falso, contiene solo espacios o supera los
            255 caracteres.
    """
    if not mensaje or mensaje.strip() == "":
        raise ValueError("El mensaje no puede estar vacío")
    if len(mensaje) > 255:
        raise ValueError("el mensaje es demasiado largo")

def validar_cantidad_pag(paginacion:int):
    """
    Comprueba que la cantidad de elementos por página esté entre 1 y 100.

    Args:
        paginacion (int): Cantidad de elementos por página.

    Returns:
        None: No devuelve valor si el número está dentro del rango.

    Raises:
        ValueError: Si el número es menor o igual a 0 o mayor que 100.
    """
    if paginacion <= 0 :
        raise ValueError("la paginacion debe ser mayor a 0")
    if paginacion > 100 :
            raise ValueError("la paginacion dpuede ser como maximo 100")

def validar_horarios_comidas(horarios_comidas, ids_validos):
    """
    Comprueba IDs, formato, orden y superposición de los horarios de comidas.

    Cada horario debe incluir `horario_inicio` y `horario_fin` como textos en
    formato `HH:MM`; puede incluir `nombre` para los mensajes de error e `id`
    para identificarlo en el error de superposición. El inicio debe ser anterior
    al fin y los rangos, ordenados por inicio, no deben superponerse.

    Args:
        horarios_comidas (dict): Mapa de ID de comida a diccionario de horario.
        ids_validos (Iterable): IDs de comida esperados. Deben coincidir
            exactamente con las claves de `horarios_comidas`.

    Returns:
        None: No devuelve valor si todos los horarios son válidos.

    Raises:
        ValueError: Si los IDs no coinciden, falta una hora, una hora no tiene
            el formato esperado, el inicio no precede al fin o dos horarios se
            superponen.
    """

    if set(horarios_comidas.keys()) != set(ids_validos):
        raise ValueError("Los horarios recibidos no corresponden a las comidas existentes.")

    rangos = []

    for id_comida, horario in horarios_comidas.items():

        hora_inicio = horario.get("horario_inicio")
        hora_fin = horario.get("horario_fin")
        nombre = horario.get("nombre")
        id_comida = horario.get("id")

        if not hora_inicio or not hora_fin:
            raise ValueError(f"Faltan horas para la comida {nombre}.")
       
        try:
            inicio = datetime.strptime(hora_inicio, "%H:%M").time()
            fin = datetime.strptime(hora_fin, "%H:%M").time()
        except ValueError:
            raise ValueError(f"El formato horario de la comida {nombre} es inválido.")

        if inicio >= fin:
            raise ValueError(
                f"La hora de inicio debe ser anterior a la hora de fin "
                f"en la comida {nombre}."
            )

        rangos.append((inicio, fin, nombre, id_comida))

    #que o haya nombres repetidos
    rangos.sort(key=lambda rango: rango[0])

    for i in range(len(rangos) - 1):
        inicio_actual, fin_actual, nombre_actual, _ = rangos[i]
        inicio_siguiente, fin_siguiente, nombre_siguiente, _ = rangos[i + 1]

        if fin_actual > inicio_siguiente:
            raise ValueError(
                f"Los horarios de las comidas {nombre_actual} y "
                f"{nombre_siguiente} se superponen."
            )

def validar_hora_cierre(hora_cierre):
    """
    Comprueba que la hora de cierre esté entre las 14:00 y las 21:00 inclusive.

    Args:
        hora_cierre (str): Hora de cierre esperada en formato `HH:MM`.

    Returns:
        None: No devuelve valor si la hora es válida.

    Raises:
        ValueError: Si la hora está vacía, sus componentes no se pueden
            convertir a números, no representan una hora válida o queda fuera
            del rango permitido.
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
