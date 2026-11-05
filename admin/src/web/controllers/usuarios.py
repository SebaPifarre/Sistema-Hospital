from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from src.core.servicios.servicio_usuarios import servicio_usuarios
from src.core.servicios.servicio_roles import servicio_roles
from src.core.servicios.servicio_sectores import ServicioSector
from src.core.servicios.servicio_personal import ServicioPersonal
from src.core.servicios.servicio_tipo_personal import servicio_tipo_personal
from src.core.servicios.servicio_menu import ServicioMenu
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.validaciones.validador_usuario import validador_usuario
from src.core.validaciones.validador_rol import validador_rol
from src.core.validaciones.validador_personal import validar_persona

from src.web.controllers.auth import requiere_permiso
from src.core.database import db
import math


# TODO: definir como trabajar con el eliminar usuario, si agregar las fk o no validar ninguna asociacion

# endpoints de la pagina, devuelven HTML

bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")

# Nombres seedeados de la BD, actualizar de ser necesario
JEFE_DE_SERVICIO = "Jefe de Servicio"
FIJO = "Residente"
GENERAL = "General"

CAMPOS_ORDENABLES = ("apellido", "correo", "fecha")

# endpoints que muestran el formulario: si fallan, se vuelve a mostrar el formulario con los datos cargados
ENDPOINTS_FORMULARIO = ("usuarios.dar_de_alta", "usuarios.modificar")


@bp.get("/")
@requiere_permiso("user_index")
def pagina_principal():
    pagina, usuarios, total, paginas = recibir_configuraciones()
    return render_template("usuarios/index.html", usuarios=usuarios, total=total, pagina=pagina, paginas=paginas,
                           roles=servicio_roles.obtener_roles(),
                            sectores=ServicioSector.get_all_sectores())


@bp.get("/nuevo/")
@requiere_permiso("user_new")
def formulario_alta():
    return render_template("usuarios/form.html", datos={}, roles=servicio_roles.obtener_roles(), accion=url_for("usuarios.dar_de_alta"))


@bp.post("/nuevo/")
@requiere_permiso("user_new")
def dar_de_alta():
    datos = leer_form()
    validador_usuario.validar_campos(datos,True)
    validador_usuario.validar_mail_unico(datos["correo_electronico"])
    validador_usuario.validar_dni_unico(datos["dni"])
    validador_rol.validar_rol(datos.get("rol_id"))    # si no hay rol, es None
    usuario = servicio_usuarios.crear_usuario(datos)
    #  si es jefe de servicio, hay que crearle un perfil personal también
    if servicio_roles.obtener_rol(datos.get("rol_id")).rol == JEFE_DE_SERVICIO:
       # solo crear si todavía no existe el perfil de personal de esa persona
        if ServicioPersonal.get_personal_by_dni(datos.get("dni")) is None:
            datos_personal = {
                "nombre": usuario.nombre,
                "apellido": usuario.apellido,
                "dni": usuario.dni,
                # asigno valores por defecto ya que son necesarios para luego modificar el personal
                "sector_id": usuario.sector_id,
                "id_tipo_personal" : servicio_tipo_personal.get_tipo_nombre(FIJO).id,
                "menu_id": ServicioMenu.get_menu_nombre(GENERAL)
            }
            ServicioPersonal.create_personal(**datos_personal)
    
    
    flash("Usuario creado exitosamente", "success")
    return redirect(url_for("usuarios.pagina_principal"))

@bp.get("/<int:id_usuario>/")
@requiere_permiso("user_show")
def detalle(id_usuario):
    validador_usuario.validar_id(id_usuario)
    usuario = servicio_usuarios.obtener_usuario_id(id_usuario)
    return render_template("usuarios/detalle.html", usuario=usuario)

@bp.get("/<int:id_usuario>/modificar/")
@requiere_permiso("user_update")
def boton_modificar(id_usuario):
    validador_usuario.validar_id(id_usuario)
    usuario_modificar = servicio_usuarios.obtener_usuario_id(id_usuario)

    return render_template("usuarios/form.html", datos=usuario_modificar, roles=servicio_roles.obtener_roles(), accion=url_for("usuarios.modificar", id_usuario=id_usuario))


@bp.post("/<int:id_usuario>/modificar/")
@requiere_permiso("user_update")
def modificar(id_usuario):
    datos = leer_form()
    validador_usuario.validar_id(id_usuario)
    # la contraseña solo se valida si se completó el campo
    validador_usuario.validar_campos(datos, "contrasenia" in datos)
    validador_rol.validar_rol(datos.get("rol_id"))
    if 'correo_electronico' in datos:
        validador_usuario.validar_mail_unico(datos['correo_electronico'], id_usuario)
    if 'dni' in datos:
            validador_usuario.validar_dni_unico(datos['dni'], id_usuario)
    usuario = servicio_usuarios.actualizar_usuario(id_usuario, datos)
    # si es JDS, actualizo su perfil como personal
    if usuario.tipo_usuario.rol == JEFE_DE_SERVICIO:
        # asumo que existe su perfil de personal
        perfil_personal = ServicioPersonal.get_personal_by_dni(usuario.dni)
        datos_personal =   {
                                    "nombre": usuario.nombre,
                                    "apellido": usuario.apellido,
                                    "dni": usuario.dni
                                }
        print(type(request.form))
        validar_persona(request.form, perfil_personal.id)
        ServicioPersonal.modify_personal(perfil_personal.id,**datos_personal)

    flash("Usuario modificado correctamente", "success")
    return redirect(url_for("usuarios.pagina_principal"))


@bp.post("/<int:id_usuario>/eliminar/")
@requiere_permiso('user_destroy')
def eliminar(id_usuario):
    validador_usuario.validar_id(id_usuario)
    validador_usuario.validar_no_admin(id_usuario)
    # validador_usuario.validar_eliminar(id_usuario)
    servicio_usuarios.eliminar_usuario(id_usuario)
    flash("Usuario eliminado correctamente", "success")
    return redirect(url_for("usuarios.pagina_principal"))


@bp.post("/<int:id_usuario>/activar/")
@requiere_permiso("user_block")
def activar(id_usuario):
    validador_usuario.validar_id(id_usuario)
    servicio_usuarios.desbloquear_usuario(id_usuario)
    flash("Usuario activado correctamente", "success")
    return redirect(url_for("usuarios.pagina_principal"))


@bp.post("/<int:id_usuario>/desactivar/")
@requiere_permiso("user_block")
def desactivar(id_usuario):
    validador_usuario.validar_id(id_usuario)
    validador_usuario.validar_no_admin(id_usuario)
    servicio_usuarios.bloquear_usuario(id_usuario)
    flash("Usuario desactivado correctamente", "success")
    return redirect(url_for("usuarios.pagina_principal"))

 



# manejadores de errores: reemplazan a los try/except de cada vista

@bp.errorhandler(HTTPException)
def error_http(e):
    return responder_error(e.description, e.code)


@bp.errorhandler(SQLAlchemyError)
def error_bbdd(e):
    return responder_error(f"Error al conectarse con la base de datos.{str(e)}", 500)


@bp.errorhandler(Exception)
def error_inesperado(e):
    return responder_error(f"Error inesperado en el sistema.{str(e)}", 500)


def responder_error(mensaje, codigo):
    # UnprocessableEntity del validador de campos trae una lista de errores: un flash por cada uno
    db.session.rollback()
    for m in (mensaje if isinstance(mensaje, list) else [mensaje]):
        flash(m, "error")
    
    # formulario: se vuelve a mostrar con lo que escribio la persona (salvo que el usuario no exista)
    if request.endpoint in ENDPOINTS_FORMULARIO and codigo != 404:
        accion = url_for(request.endpoint, **request.view_args)
        return render_template("usuarios/form.html", datos=request.form, roles=servicio_roles.obtener_roles(), accion=accion), codigo

    # si falla el propio listado no se puede redirigir a si mismo (bucle infinito)
    if request.endpoint == "usuarios.pagina_principal":
        return render_template("usuarios/index.html", usuarios=[], total=0, pagina=1, paginas=1), codigo

    return redirect(url_for("usuarios.pagina_principal"))


# metodos

def leer_form():
    datos = {
        "nombre": request.form.get("nombre", "").strip(),
        "apellido": request.form.get("apellido", "").strip(),
        "correo_electronico": request.form.get("correo_electronico", "").strip(),
        "rol_id": request.form.get("rol_id", type=int),
        "dni": request.form.get("dni",type=int),
    }
    contrasenia = request.form.get("contrasenia", "")
    if contrasenia:    # en la modificacion, si viene vacia se conserva la actual
        datos["contrasenia"] = contrasenia
    return datos


def recibir_configuraciones():
    filtros = {
        "nombre": request.args.get("nombre", "").strip() or None,
        "correo": request.args.get("correo", "").strip() or None,
        "dni": request.args.get("dni", type=int),
        "estado": {"activo": True, "inactivo": False}.get(request.args.get("estado")),
        "rol_id": request.args.get("rol", type=int),
        "sector_id": request.args.get("sector", type=int),
        "eliminado": request.args.get("eliminados") == "1",
    }
    sort_by = request.args.get("sort_by", "apellido")
    order = "desc" if request.args.get("order") == "desc" else "asc"
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    por_pagina = Paginacion_Service().obtener_paginacion().elementos_por_pagina
    usuarios, total = servicio_usuarios.obtener_usuarios_paginados(filtros, sort_by, order, pagina, por_pagina)
    paginas = max(math.ceil(total / por_pagina), 1)
    return pagina, usuarios, total, paginas

