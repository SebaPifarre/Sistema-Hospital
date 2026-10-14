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
    # la plantilla es el mismo formato, sin filas
    return csv_con_filas([])


def csv_con_filas(filas):
    """Arma un CSV con el formato de la plantilla y las filas indicadas (dicts {columna: valor}).
    Sirve para la plantilla y para devolver las filas que no se pudieron importar."""
    salida = io.StringIO()
    escritor = csv.writer(salida, delimiter=SEPARADOR, lineterminator="\n")    # pone comillas cuando un valor tiene el separador
    escritor.writerow(COLUMNAS)
    for fila in filas:
        escritor.writerow([fila.get(columna, "") for columna in COLUMNAS])
    # "sep=;" le dice a Excel que separe las columnas con ; sin importar su configuracion regional,
    # y el BOM (el caracter "\ufeff", invisible) hace que abra bien las tildes
    return "\ufeff" + f"sep={SEPARADOR}\n" + salida.getvalue()


def validar_csv(archivo):
    """Comprueba que el archivo tenga el formato de la plantilla y devuelve la lista de filas,
    cada una como dict {columna: valor}. Si el formato no es correcto levanta BadRequest con el motivo."""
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
    """Devuelve (lector, lineas_salteadas). Saltea la linea 'sep=;' que Excel pone antes del encabezado
    y elige el separador (; o ,) segun el encabezado, porque Excel guarda con el de su configuracion regional."""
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
    # utf-8 (con o sin BOM) y, si no, el que usa Excel en Windows
    for codificacion in ("utf-8-sig", "cp1252"):
        try:
            return contenido.decode(codificacion)
        except UnicodeDecodeError:
            continue
    raise BadRequest("No se pudo leer el texto del archivo: guardelo como CSV con codificacion UTF-8")


def normalizar(texto):
    """Minusculas, sin tildes y con los espacios ordenados: ' Menú  ' -> 'menu'. Sirve tambien para comparar nombres del catalogo."""
    sin_tildes = unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode()
    return " ".join(sin_tildes.lower().split())
