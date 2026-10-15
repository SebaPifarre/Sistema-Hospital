import math

from flask import Blueprint, Response, render_template, request, redirect, url_for, flash, session, abort
from werkzeug.exceptions import HTTPException, BadRequest, Conflict

from src.core.servicios.servicio_personal import ServicioPersonal as servicio
from src.core.servicios.servicio_importacion_personal import ServicioImportacionPersonal as ImportacionPersonal
from src.core.servicios.servicio_sectores import ServicioSector
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.validaciones import validador_personal as validador
from src.core.validaciones import validador_csv
from src.web.controllers.auth import requiere_permiso, obtener_usuario_id


bp = Blueprint("personal", __name__, url_prefix="/personal")

ORDENES = ("apellido", "dni", "fecha")
SENTIDOS = ("asc", "desc")


@bp.get("/")
@requiere_permiso("personal_index")
def pagina_principal():
    orden = request.args.get("orden", "apellido")
    if orden not in ORDENES:
        orden = "apellido"
    sentido = request.args.get("sentido", "asc")
    if sentido not in SENTIDOS:
        sentido = "asc"
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    por_pagina = Paginacion_Service().obtener_paginacion().elementos_por_pagina

    criterios = validador.validar_consulta(usuario_actual(), leer_criterios())
    personal, total = servicio.buscar_personal(
        criterios, orden=orden, sentido=sentido, pagina=pagina, por_pagina=por_pagina
    )
    paginas = max(math.ceil(total / por_pagina), 1)
    return render_template("personal/index.html", personal=personal, total=total, pagina=pagina, paginas=paginas,
                           orden=orden, sentido=sentido, filtros=request.args, **catalogos())


@bp.get("/nuevo/")
@requiere_permiso("personal_new")
def formulario_alta():
    return render_template("personal/form.html", datos={}, accion=url_for("personal.dar_de_alta"), **catalogos_formulario())


@bp.post("/nuevo/")
@requiere_permiso("personal_new")
def dar_de_alta():
    try:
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
    persona = servicio.get_personal_by_id(id_personal)
    if persona is None:
        flash("Personal no encontrado", "error")
        return redirect(url_for("personal.pagina_principal"))

    return render_template("personal/form.html", datos=persona,
                           accion=url_for("personal.modificar", id_personal=id_personal),
                           **catalogos_formulario(id_personal))


@bp.post("<int:id_personal>/modificar/")
@requiere_permiso("personal_update")
def modificar(id_personal):
    if servicio.get_personal_by_id(id_personal) is None:
        flash("Personal no encontrado", "error")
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
    if servicio.get_personal_by_id(id_personal) is None:
            flash("Personal no encontrado", "error")
            return redirect(url_for("personal.pagina_principal"))
    try:
        eliminar = validador.validar_para_eliminar(id_personal)
        if eliminar:
            servicio.eliminar_personal(id_personal)
            flash("Personal eliminado correctamente", "success")
        else:
            servicio.deactivate_personal(id_personal)
            flash("El personal tenia pedidos asociados y fue desactivado", "success")
    except HTTPException as e:
        flash(e.description, "error")
        return redirect(url_for("personal.pagina_principal")), e.code

    return redirect(url_for("personal.pagina_principal"))


@bp.get("/importar/")
@requiere_permiso("personal_new")
def formulario_importar():
    return render_template("personal/importar.html")


@bp.post("/importar/")
@requiere_permiso("personal_new")
def importar():
    try:
        filas = validador_csv.validar_csv(request.files.get("archivo"))
    except HTTPException as e:    # el archivo no tiene el formato de la plantilla: no se importa nada
        flash(e.description, "error")
        return render_template("personal/importar.html"), e.code

    resultado = ImportacionPersonal.importar_personal(filas)
    return render_template("personal/importar.html", resultado=resultado, columnas=validador_csv.COLUMNAS)


@bp.post("/importar/rechazadas/")
@requiere_permiso("personal_new")
def descargar_rechazadas():
    # las filas rechazadas viajan en el formulario de la pagina de resultados: un campo por columna y por fila,
    # asi que cada columna llega como una lista y las filas se rearman por posicion
    listas = [request.form.getlist(columna) for columna in validador_csv.COLUMNAS]
    filas = [dict(zip(validador_csv.COLUMNAS, valores)) for valores in zip(*listas)]
    if not filas:
        flash("No hay filas rechazadas para descargar", "error")
        return redirect(url_for("personal.formulario_importar"))

    return Response(
        validador_csv.csv_con_filas(filas),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=personal_rechazado.csv"},
    )


@bp.get("/importar/plantilla/")
@requiere_permiso("personal_new")
def descargar_plantilla():
    # el formato sale de las mismas constantes que usa el validador, asi que la plantilla siempre se puede importar
    return Response(
        validador_csv.plantilla_csv(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=plantilla_personal.csv"},
    )



def usuario_actual():
    # el usuario de la sesion; si ya no existe o esta dado de baja no se sigue (nunca se consulta sin restriccion)
    usuario = obtener_usuario_id(session.get("user_id"))
    if usuario is None or usuario.borrado_logico:
        abort(401)
    return usuario


def leer_criterios():
    return {
        "dni": request.args.get("dni", "").strip() or None,
        "texto": request.args.get("texto", "").strip() or None,
        "sector_id": request.args.get("sector", type=int),
        "tipo_id": request.args.get("tipo", type=int),
        "activo": {"activo": True, "inactivo": False}.get(request.args.get("estado")),
    }


def catalogos():
    return {"sectores": ServicioSector.get_all_sectores(),
            "tipos": servicio.get_tipos_personal(),
            "menus": servicio.get_menus()}


def catalogos_formulario(id_personal=None):
    # el formulario solo ofrece sectores activos; al modificar se conserva el sector actual de la persona aunque se haya desactivado
    sectores = list(ServicioSector.get_all_sectores_activos())
    persona = servicio.get_personal_by_id(id_personal) if id_personal else None
    if persona is not None and persona.sector_id is not None and all(s.id != persona.sector_id for s in sectores):
        sector_actual = ServicioSector.get_sector_by_id(persona.sector_id)
        if sector_actual is not None:
            sectores.append(sector_actual)
    return {**catalogos(), "sectores": sectores}
