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

def preparar_filas_csv(resultados):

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