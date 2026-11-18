import math

from flask import Blueprint, Response, render_template, request, redirect, url_for, flash, session, abort
from werkzeug.exceptions import HTTPException, BadRequest, Conflict, NotFound

from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.servicio_importacion_personal import ServicioImportacionPersonal as ImportacionPersonal
from src.core.servicios.servicio_sectores import ServicioSector
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.validaciones import validador_personal as validador
from src.core.validaciones import validador_csv
from src.web.controllers.auth import requiere_permiso

"""
Gestión del personal en la aplicación privada (solo admins).

Listado con filtros y paginación, alta, modificación, baja e imporatación.
"""


bp = Blueprint("personal", __name__, url_prefix="/personal")


@bp.get("/")
@requiere_permiso("personal_index")
def pagina_principal():
    """
    Página principal que lista el personal con filtros y paginación.
    Pasa catalogos en el template para ver los sectores inactivos también
    """

    orden, sentido = validador.validar_orden(request.args.get("orden"), request.args.get("sentido"))
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    por_pagina = Paginacion_Service().obtener_paginacion().elementos_por_pagina

    # obtiene los criterios de un helper que lee los filtros de la request
    criterios = leer_criterios()

    # en base a los criterios busca el personal y la cantidad total
    # para poder calcular la cantidad de páginas y mostrar la paginación
    personal, total = servicio.buscar_personal(
        criterios, orden=orden, sentido=sentido, pagina=pagina, por_pagina=por_pagina
    )

    # calcula la cantidad de páginas y asegura que sea al menos 1
    paginas = max(math.ceil(total / por_pagina), 1)
    return render_template("personal/index.html", personal=personal, total=total, pagina=pagina, paginas=paginas,
                           orden=orden, sentido=sentido, filtros=request.args, **catalogos())


@bp.get("/nuevo/")
@requiere_permiso("personal_new")
def formulario_alta():
    """
    Muestra el formulario para dar de alta un nuevo miembro del personal.
    Pasa catalogos_formulario en el template porque solo puede mostrar los 
    secotres activos para dar de alta.
    """
    return render_template("personal/form.html", datos={}, accion=url_for("personal.dar_de_alta"), **catalogos_formulario())


@bp.post("/nuevo/")
@requiere_permiso("personal_new")
def dar_de_alta():
    """
    Procesa el formulario para dar de alta un nuevo miembro del personal.
    Pasa catalogos_formulario en el template porque solo puede mostrar los 
    secotres activos para dar de alta.
    """
    try:
        # El validador recibe el form para poder reutilizarlo con la api
        # y el importe masivo
        datos = validador.validar_persona(request.form)
    except HTTPException as e:
        flash(e.description, "error")
        return render_template("personal/form.html", datos=request.form, accion=url_for("personal.dar_de_alta"),
                               **catalogos_formulario()), e.code

    servicio.create_personal(**datos)
    flash("Personal creado", "success")
    return redirect(url_for("personal.pagina_principal"))


@bp.get("<int:id_personal>/modificar/")
@requiere_permiso("personal_update")
def boton_modificar(id_personal):
    """
    Muestra el formulario para modificar un miembro del personal existente.
    """
    try:
        persona = validador.validar_existe(id_personal)
    except NotFound as e:
        flash(e.description, "error")
        return redirect(url_for("personal.pagina_principal"))

    return render_template("personal/form.html", datos=persona,
                           accion=url_for("personal.modificar", id_personal=id_personal),
                           **catalogos_formulario(id_personal))


@bp.post("<int:id_personal>/modificar/")
@requiere_permiso("personal_update")
def modificar(id_personal):
    """
    Procesa el formulario para modificar un miembro del personal existente.
    """
    try:
        validador.validar_existe(id_personal)
    except NotFound as e:
        flash(e.description, "error")
        return redirect(url_for("personal.pagina_principal"))

    try:
        datos = validador.validar_persona(request.form, id_personal)
    except HTTPException as e:
        flash(e.description, "error")
        return render_template("personal/form.html", datos=request.form,
                               accion=url_for("personal.modificar", id_personal=id_personal),
                               **catalogos_formulario(id_personal)), e.code

    servicio.modify_personal(id_personal, **datos)
    flash("Personal modificado correctamente", "success")
    return redirect(url_for("personal.pagina_principal"))


@bp.post("<int:id_personal>/eliminar/")
@requiere_permiso("personal_destroy")
def eliminar(id_personal):
    """
    Procesa el formulario para eliminar un miembro del personal existente.
    Elimna si no tiene pedidos asociados, sino lo desactiva.
    """
    try:
        validador.validar_existe(id_personal)
    except NotFound as e:
        flash(e.description, "error")
        return redirect(url_for("personal.pagina_principal"))

    if validador.validar_para_eliminar(id_personal):
        servicio.eliminar_personal(id_personal)
        flash("Personal eliminado correctamente", "success")
    else:
        servicio.desactivar_personal(id_personal)
        flash("El personal tenia pedidos asociados y fue desactivado", "success")
    return redirect(url_for("personal.pagina_principal"))


@bp.get("/importar/")
@requiere_permiso("personal_new")
def formulario_importar():
    """
    Muestra el formulario para importar un archivo con datos de personal.
    """
    return render_template("personal/importar.html")


@bp.post("/importar/")
@requiere_permiso("personal_new")
def importar():
    """
    Importa personal desde un CSV con el formato de la plantilla.
    
    """
    try:
        # obtiene cada fila para procesar una por una
        # también verifica que sea el formato correcto de la plantilla.
        filas = validador_csv.validar_csv(request.files.get("archivo"))
    except HTTPException as e:    # el archivo no tiene el formato de la plantilla: no se importa nada
        flash(e.description, "error")
        return render_template("personal/importar.html"), e.code

    resultado = ImportacionPersonal.importar_personal(filas)
    return render_template("personal/importar.html", resultado=resultado, columnas=validador_csv.COLUMNAS)


@bp.post("/importar/rechazadas/")
@requiere_permiso("personal_new")
def descargar_rechazadas():
    """
    Las filas rechazadas viajan en el formulario de la página de resultados: un campo por columna y por fila
    Cada columna llega como una lista y las filas se rearman por posición.
    """
    # valores de cada columna: {"dni": ["111", "222"], "nombre": ["Ana", "Luis"], ...}
    valores_por_columna = {}
    for columna in validador_csv.COLUMNAS:
        valores_por_columna[columna] = request.form.getlist(columna)

    # cantidad de filas = la de la columna con menos valores (si alguna viniera incompleta no se arma una fila a medias)
    cantidad_filas = len(valores_por_columna[validador_csv.COLUMNAS[0]])
    for valores in valores_por_columna.values():
        cantidad_filas = min(cantidad_filas, len(valores))

    # la fila i toma el valor de la posicion i de cada columna
    # arma las filas rechazadas para pasarlas al validador y generar el csv de salida
    filas = []
    for i in range(cantidad_filas):
        fila = {}
        for columna in validador_csv.COLUMNAS:
            fila[columna] = valores_por_columna[columna][i]
        filas.append(fila)

    if not filas:
        flash("No hay filas rechazadas para descargar", "error")
        return redirect(url_for("personal.formulario_importar"))

    # genera el csv de salida para descargar desde el navegador en vez de mostrar una página
    return Response(
        validador_csv.csv_con_filas(filas),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=personal_rechazado.csv"},
    )


@bp.get("/importar/plantilla/")
@requiere_permiso("personal_new")
def descargar_plantilla():
    """
    Descarga la plantilla de importación de personal.
    El formato sale de las mismas constantes que usa el validador,
    asi que la plantilla siempre se puede importar.
    """
    return Response(
        validador_csv.plantilla_csv(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=plantilla_personal.csv"},
    )



def leer_criterios():
    """
    Lee los criterios de búsqueda desde los parámetros de la URL.
    """
    return {
        "dni": request.args.get("dni", "").strip() or None,
        "texto": request.args.get("texto", "").strip() or None,
        "sector_id": request.args.get("sector", type=int),
        "tipo_id": request.args.get("tipo", type=int),
        "activo": {"activo": True, "inactivo": False}.get(request.args.get("estado")),
    }


def catalogos():
    """
    Obtiene los catálogos necesarios para el formulario de personal.
    Trae todos los sectores, incluso los inactivos, porque se pueden
    modificar personas que ya los tengan asignados.
    """
    return {"sectores": ServicioSector.get_all_sectores(),
            "tipos": servicio.get_tipos_personal(),
            "menus": servicio.get_menus()}


def catalogos_formulario(id_personal=None):
    """
    Obtiene los catálogos necesarios para el formulario de personal.
    Obtiene la persona que se está modificando si la hay porque 
    se puede llamar desde modficar o desde dar de alta.
    """
    # el formulario solo ofrece sectores activos; al modificar se conserva el sector actual de la persona aunque se haya desactivado
    # el sector Residentes no se ofrece: no tiene Jefes de Servicio, asi que nadie podria pedir comida para su personal
    sectores = [s for s in ServicioSector.get_all_sectores_activos() if not s.es_residentes]
    
    # Si se está modificando, se obtiene la persona y se agrega su sector a la lista de sectores si no está activo
    persona = servicio.get_personal_by_id(id_personal) if id_personal else None
    if persona is not None and persona.sector_id is not None and all(s.id != persona.sector_id for s in sectores):
        sector_actual = ServicioSector.get_sector_by_id(persona.sector_id)
        if sector_actual is not None:
            sectores.append(sector_actual)
    return {**catalogos(), "sectores": sectores}
