"""Validación y armado de los CSV de importación masiva de personal.

El formato es el de la plantilla que se descarga: columnas ``COLUMNAS`` separadas
por ``;`` (al leer también se acepta la coma), con un máximo de ``MAX_FILAS`` filas
y ``MAX_BYTES`` bytes. Acá solo se valida la estructura del archivo; los datos de
cada fila los valida ``validador_personal``.

Las funciones de lectura lanzan ``BadRequest`` (400) con el motivo si el archivo no cumple.
"""
import csv
import io
import re
import unicodedata
from werkzeug.exceptions import BadRequest

# formato del CSV de importacion de personal: es el mismo que tiene la plantilla que se descarga
SEPARADOR = ";"    # el de la plantilla; al leer tambien se acepta la coma
COLUMNAS = ("dni", "nombre", "apellido", "tipo", "sector", "menu")    

MAX_BYTES = 2 * 1024 * 1024    # 2 MB
MAX_FILAS = 1000


def plantilla_csv():
    """Arma la plantilla de importación: el encabezado y ninguna fila.

    Returns:
        El contenido del CSV, como texto, listo para descargar.
    """
    return csv_con_filas([])


def csv_con_filas(filas):
    """Arma un CSV con el formato de la plantilla y las filas indicadas.

    Sirve para la plantilla y para devolver las filas que no se pudieron importar.
    El texto empieza con la línea ``sep=;`` y con un BOM para que Excel abra bien
    las columnas y las tildes.

    Args:
        filas: lista de dicts ``{columna: valor}``. Las columnas que falten quedan vacías.

    Returns:
        El contenido del CSV, como texto.
    """
    salida = io.StringIO()
    escritor = csv.writer(salida, delimiter=SEPARADOR, lineterminator="\n")    # pone comillas cuando un valor tiene el separador
    escritor.writerow(COLUMNAS)
    for fila in filas:
        escritor.writerow([fila.get(columna, "") for columna in COLUMNAS])
    # "sep=;" le dice a Excel que separe las columnas con ; sin importar su configuracion regional,
    # y el BOM (el caracter "\ufeff", invisible) hace que abra bien las tildes
    return "\ufeff" + f"sep={SEPARADOR}\n" + salida.getvalue()


def validar_csv(archivo):
    """Comprueba que el archivo tenga el formato de la plantilla y devuelve sus filas.

    Controla el archivo (extensión, tamaño, codificación), que el encabezado sea
    el de la plantilla y que cada fila tenga la cantidad de columnas correcta.
    Las filas vacías se ignoran y los valores se devuelven sin espacios en los extremos.

    Args:
        archivo: archivo subido (``FileStorage``), o None si no se eligió ninguno.

    Returns:
        Lista de dicts ``{columna: valor}``, uno por fila, con todo en texto.

    Raises:
        BadRequest: 400, el archivo no existe, no es un CSV de texto, supera los
            límites, el encabezado no es el de la plantilla, una fila tiene otra
            cantidad de columnas o no tiene filas para importar.
    """
    lector, salteadas = preparar_lectura(decodificar(leer_bytes(archivo)))

    encabezado = next(lector, None)
    if [normalizar(c) for c in encabezado or []] != list(COLUMNAS):
        raise BadRequest("El archivo no tiene el formato de la plantilla. El encabezado tiene que ser: "
                         + SEPARADOR.join(COLUMNAS) + " (separado por ; o por ,)")

    filas = []
    for fila in lector:
        if not any(celda.strip() for celda in fila):
            continue    # fila vacia
        if len(fila) != len(COLUMNAS):
            # no hay fila que mostrar (se rechaza el archivo), asi que se indica donde esta con la linea del archivo y como empieza
            inicio = SEPARADOR.join(fila)[:50]
            raise BadRequest(f'Linea {lector.line_num + salteadas} ("{inicio}"): tiene {len(fila)} columnas y el formato tiene {len(COLUMNAS)}')
        if len(filas) >= MAX_FILAS:
            raise BadRequest(f"El archivo supera el maximo de {MAX_FILAS} filas")
        filas.append({col: celda.strip() for col, celda in zip(COLUMNAS, fila)})

    if not filas:
        raise BadRequest("El archivo no tiene filas para importar")
    return filas


def preparar_lectura(texto):
    """Prepara la lectura del CSV a partir de su texto.

    Saltea la línea ``sep=;`` que Excel pone antes del encabezado y elige el
    separador (``;`` o ``,``) según el encabezado, porque Excel guarda con el de
    su configuración regional.

    Args:
        texto: contenido del archivo, ya decodificado.

    Returns:
        Tupla ``(lector, lineas_salteadas)``: un ``csv.reader`` posicionado en el
        encabezado, y la cantidad de líneas salteadas (0 o 1), para informar bien
        el número de línea en los errores.
    """
    archivo = io.StringIO(texto)
    salteadas = 0
    posicion = archivo.tell()
    linea = archivo.readline()

    # Esto lo agregue porque Excel guarda los CSV con un encabezado "sep=;"
    if re.fullmatch(r"sep=.?[;,\s]*", linea.strip(), re.IGNORECASE):
        salteadas = 1
        posicion = archivo.tell()
        linea = archivo.readline()
    archivo.seek(posicion)    # el lector arranca en el encabezado
    separador = ";" if linea.count(";") >= linea.count(",") else ","
    return csv.reader(archivo, delimiter=separador), salteadas


def leer_bytes(archivo):
    """Controla el archivo subido y devuelve su contenido en bytes.

    Args:
        archivo: archivo subido (``FileStorage``), o None si no se eligió ninguno.

    Returns:
        El contenido del archivo.

    Raises:
        BadRequest: 400, no se eligió archivo, no termina en ``.csv``, supera
            ``MAX_BYTES`` o parece binario (por ejemplo un ``.xlsx``).
    """
    if archivo is None or not archivo.filename:
        raise BadRequest("Seleccione un archivo CSV")
    if not archivo.filename.lower().endswith(".csv"):
        raise BadRequest("El archivo debe tener extension .csv")
    contenido = archivo.read(MAX_BYTES + 1)
    if len(contenido) > MAX_BYTES:
        raise BadRequest(f"El archivo supera el tamaño maximo de {MAX_BYTES // (1024 * 1024)} MB")
    if b"\x00" in contenido:
        raise BadRequest("El archivo no parece un CSV de texto (¿es un Excel .xlsx?). Guardelo como CSV")
    return contenido


def decodificar(contenido):
    """Convierte los bytes del archivo en texto.

    Prueba UTF-8 (con o sin BOM) y, si no, cp1252, que es el que usa Excel en Windows.

    Args:
        contenido: bytes del archivo.

    Returns:
        El texto del archivo.

    Raises:
        BadRequest: 400, no se pudo decodificar con ninguna de las dos.
    """
    for codificacion in ("utf-8-sig", "cp1252"):
        try:
            return contenido.decode(codificacion)
        except UnicodeDecodeError:
            continue
    raise BadRequest("No se pudo leer el texto del archivo: guardelo como CSV con codificacion UTF-8")


def normalizar(texto):
    """Pasa el texto a minúsculas, sin tildes y con los espacios ordenados.

    Por ejemplo, ``' Menú  '`` pasa a ``'menu'``. Sirve para comparar el encabezado
    y los nombres del catálogo (tipos, sectores y menús) sin depender de cómo estén escritos.

    Args:
        texto: texto a normalizar.

    Returns:
        El texto normalizado.
    """
    sin_tildes = unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode()
    return " ".join(sin_tildes.lower().split())


def validar_formato(formato, fecha_desde, fecha_hasta):
    """Normaliza y valida el formato de salida de una consulta.

    Si `formato` está vacío, usa `json`. Para `csv` exige que se indiquen ambos
    extremos del rango; no valida aquí el contenido ni el orden de las fechas.

    Args:
        formato (str | None): Formato solicitado (`json` o `csv`), sin distinguir
            mayúsculas.
        fecha_desde (str | None): Inicio del rango, requerido para CSV.
        fecha_hasta (str | None): Fin del rango, requerido para CSV.

    Returns:
        str: Formato normalizado en minúsculas.

    Raises:
        ValueError: Si el formato no es `json` ni `csv`, o si se solicita CSV
            sin ambas fechas.
    """
    formato = (formato or "json").lower()

    if formato not in ("json", "csv"):
        raise ValueError("Formato inválido. Los formatos permitidos son 'json' y 'csv'.")

    if formato == "csv" and (not fecha_desde or not fecha_hasta):
        raise ValueError("Para exportar a CSV debe indicar fecha_desde y fecha_hasta.")

    return formato
