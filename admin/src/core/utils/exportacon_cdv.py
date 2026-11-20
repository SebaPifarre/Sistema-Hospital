import csv
import io
from flask import Response 

def crear_respuesta_csv(filas, columnas, nombre_archivo):
    """
    Crea una respuesta Flask para descargar filas como un archivo CSV.

    Usa punto y coma como separador, agrega una marca BOM UTF-8 para facilitar
    la apertura en hojas de cálculo y deja vacías las columnas ausentes en una fila.

    Args:
        filas (Iterable[dict]): Filas a escribir; cada una se consulta por las
            claves indicadas en `columnas`.
        columnas (Sequence[str]): Claves y encabezados, en el orden de salida.
        nombre_archivo (str): Nombre incluido en el encabezado de descarga.

    Returns:
        flask.Response: Respuesta con contenido CSV, tipo `text/csv` y el
        encabezado `Content-Disposition` para descargar el archivo.
    """
    salida = io.StringIO()
    escritor = csv.writer(salida, delimiter=";", lineterminator="\n")

    escritor.writerow(columnas)

    for fila in filas:
        escritor.writerow([
            fila.get(columna, "")
            for columna in columnas
        ])

    contenido = "\ufeff" + salida.getvalue()

    return Response(
        contenido,
        mimetype="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{nombre_archivo}"'
        }
    )

def preparar_filas_csv(resultados):
    """Agrupa resultados de solicitudes por persona y fecha para exportarlos.

    Cada elemento de `resultados` debe ser un par `(solicitud, personal)`.
    Para cada par persona-fecha crea una fila con sus datos y marca con `Sí`
    las comidas reconocidas. Si personal no tiene sector, usa `Residentes`.

    Args:
        resultados (Iterable[tuple]): Pares de modelos `Solicitud` y `Personal`.

    Returns:
        list[dict]: Filas con fecha, apellido y nombre, DNI, sector, las cuatro
        comidas y tipo de menú, listas para `crear_respuesta_csv`.
    """

    personas = {}

    for solicitud, personal in resultados:

        clave = (personal.id, solicitud.fecha_para_retiro)

        if clave not in personas:
            personas[clave] = {
                "fecha": solicitud.fecha_para_retiro,
                "apellido y nombre": (
                    f"{personal.apellido}, {personal.nombre}"
                ),
                "DNI": personal.dni,
                "sector": (
                    personal.sector.nombre
                    if personal.sector else "Residentes"
                ),
                "desayuno": "",
                "almuerzo": "",
                "merienda": "",
                "cena": "",
                "tipo de menú": solicitud.menu.name
            }

        comida = solicitud.tipo_comida.tipo.lower()

        if comida in ("desayuno", "almuerzo", "merienda", "cena"):
            personas[clave][comida] = "Sí"

    return list(personas.values())
