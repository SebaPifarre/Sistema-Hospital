import csv
import io
from flask import Response 

def crear_respuesta_csv(filas, columnas, nombre_archivo):
    """
    Genera una respuesta HTTP para descargar un archivo CSV.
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