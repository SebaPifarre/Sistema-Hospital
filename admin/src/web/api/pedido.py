from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.core.servicios.servicio_pedidos import ServicioPedido as servicio
from src.core.validaciones.validador_pedido import validar_crear_pedido


# endpoints de la pagina, devuelven HTML

#Blueprint -> forma de agrupar rutas x tema.
bp = Blueprint("api_pedidos", __name__, url_prefix="/pedidos")

'''
Crea un pedido con sus solicitudes nominadas.
    
    Rol: Jefe de Servicio.
    Códigos de respuesta:
        201: Pedido creado exitosamente.
        400: Datos inválidos o persona inactiva/sin asignación.
        401: Token ausente o inválido.
        403: No posee rol de Jefe de Servicio.
        409: Ya existe un pedido para el mismo sector y fecha.

    obtener usuario autenticado y su sector
    obtener y validar el json recibido
    invocar la capa de servicios capturando excepciones de dominio
'''

@bp.post("/crear-pedido")
# @login_required
# @roles_required("Jefe de Servicio")
def crear_pedido():
    # current_user = get_current_user()
    # id_sector = current_user.sector_id
    id_sector_autenticado = 1  # Obtenido de la sesión/token

    



@bp.get("/")
def pagina_principal():
    return render_template("pedidos/index.html", sectores=servicio.get_all_sectores())

@bp.get("/cr")
def formulario_alta():
    return render_template("sectores/form.html", datos={})


@bp.post("/nuevo")
def dar_de_alta():
    nom = request.form.get("nombre")
    desc = request.form.get("descripcion")
    try:
        validar_sector(nom, desc)
    except ValueError as e:
        for err in e.args[0].values():
            flash(err, "error")
        return render_template("sectores/form.html", datos=request.form), 400

    servicio.create_sector(nom, desc)
    flash("Sector creado", "success")
    return redirect(url_for("sectores.pagina_principal"))