import csv
import io
import unicodedata
from werkzeug.exceptions import BadRequest

# columnas del formato de importacion de personal; el sector puede venir vacio (los residentes no tienen)
COLUMNAS = ("dni", "nombre", "apellido", "tipo", "sector", "menu")
OBLIGATORIAS = ("dni", "nombre", "apellido", "tipo", "menu")

# nombres con los que se acepta cada columna (ya normalizados: sin tildes ni mayusculas)
ALIAS = {
    "dni": {"dni", "documento", "nro documento", "numero de documento"},
    "nombre": {"nombre", "nombres"},
    "apellido": {"apellido", "apellidos"},
    "tipo": {"tipo", "tipo de personal", "tipo personal"},
    "sector": {"sector", "servicio"},
    "menu": {"menu", "tipo de menu", "tipo menu"},
}

MAX_BYTES = 2 * 1024 * 1024    # 2 MB
MAX_FILAS = 1000
CODIFICACIONES = ("utf-8-sig", "cp1252")    # utf-8 (con o sin BOM) y el que usa Excel en Windows


def leer_csv(archivo):
    """Valida y lee el CSV subido. Devuelve [(numero_de_linea, fila)], con la fila como dict {columna: valor}.
    Levanta BadRequest con el motivo si el archivo en si no se puede usar; los errores de cada fila los informa quien importa."""
    contenido = leer_bytes(archivo)
    texto = decodificar(contenido)
    separador, texto, descartadas = detectar_separador(texto)

    lector = csv.DictReader(io.StringIO(texto), delimiter=separador)
    columnas = mapear_columnas(lector.fieldnames)

    filas = []
    for fila in lector:
        # DictReader pone en None las celdas que faltan, y en la clave None las que sobran
        valores = {col: ((fila.get(original) or "").strip() if original is not None else "")
                   for col, original in columnas.items()}
        if not any(valores.values()):
            continue    # fila vacia
        if len(filas) >= MAX_FILAS:
            raise BadRequest(f"El archivo supera el maximo de {MAX_FILAS} filas")
        # el numero de linea es el del archivo original, aunque se haya sacado la linea "sep=;"
        filas.append((lector.line_num + descartadas, valores))

    if not filas:
        raise BadRequest("El archivo no tiene filas para importar")
    return filas


def leer_bytes(archivo):
    if archivo is None or not archivo.filename:
        raise BadRequest("Seleccione un archivo CSV")
    if not archivo.filename.lower().endswith(".csv"):
        raise BadRequest("El archivo debe tener extension .csv")
    contenido = archivo.read(MAX_BYTES + 1)
    if len(contenido) > MAX_BYTES:
        raise BadRequest(f"El archivo supera el tamaño maximo de {MAX_BYTES // (1024 * 1024)} MB")
    if not contenido.strip():
        raise BadRequest("El archivo esta vacio")
    if b"\x00" in contenido:
        raise BadRequest("El archivo no parece un CSV de texto (¿es un Excel .xlsx?). Guardelo como CSV")
    return contenido


def decodificar(contenido):
    for codificacion in CODIFICACIONES:
        try:
            return contenido.decode(codificacion)
        except UnicodeDecodeError:
            continue
    raise BadRequest("No se pudo leer el texto del archivo: guardelo como CSV con codificacion UTF-8")


def detectar_separador(texto):
    """Elige el separador mas usado en el encabezado.
    Devuelve (separador, texto, cuantas lineas se sacaron): Excel puede empezar el archivo con una linea 'sep=;' que no es un dato."""
    lineas = texto.splitlines()
    if lineas and lineas[0].strip().lower().startswith("sep=") and len(lineas[0].strip()) == 5:
        return lineas[0].strip()[4], "\n".join(lineas[1:]), 1
    encabezado = next((linea for linea in lineas if linea.strip()), "")
    separador = max(";,\t", key=encabezado.count)
    return (separador if encabezado.count(separador) else ","), texto, 0


def mapear_columnas(encabezados):
    """Relaciona cada columna del formato con el nombre que tiene en el archivo: {"dni": "Documento", ...}."""
    if not encabezados:
        raise BadRequest("El archivo no tiene encabezado")

    columnas = {}
    for original in encabezados:
        if original is None:
            continue
        nombre = normalizar(original)
        for columna, alias in ALIAS.items():
            if nombre in alias:
                if columna in columnas:
                    raise BadRequest(f"La columna '{columna}' aparece mas de una vez en el archivo")
                columnas[columna] = original
                break    # las columnas que no son del formato se ignoran

    faltantes = [c for c in OBLIGATORIAS if c not in columnas]
    if faltantes:
        raise BadRequest("Faltan columnas en el archivo: " + ", ".join(faltantes))
    # el sector es opcional: si no esta la columna, todas las filas lo tienen vacio
    columnas.setdefault("sector", None)
    return columnas


def normalizar(texto):
    """Minusculas, sin tildes y con los espacios ordenados: ' Menú  ' -> 'menu'. Sirve tambien para comparar nombres del catalogo."""
    sin_tildes = unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode()
    return " ".join(sin_tildes.lower().split())
