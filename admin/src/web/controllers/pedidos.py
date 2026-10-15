from flask import Blueprint, render_template, redirect, request, flash, session, url_for
from psycopg import logger
from src.core.validaciones.validador_pedido import validar_crear_pedido
# from src.web.handlers.roles import requiere_permiso
from src.core.servicios import servicio_pedidos
import logging

pedidos_bp=Blueprint("pedidos",__name__, url_prefix="/requests")
servicio = servicio_pedidos()
logger = logging.getLogger(__name__)

@pedidos_bp.route("", methods=['POST', 'GET'])
#@requiere_permiso("crear_pedido")
def crear_pedido():
    try:
        if request.method == 'GET':
            return render_template("requests/crear_pedido.html")
        elif request.method == 'POST':
            datos = {
                'periodicidad': request.form.get('periodicidad'),
                'fecha_inicio': request.form.get('fecha_inicio'),
                'fecha_fin': request.form.get('fecha_fin'),
                'personas_desayuno': request.form.getlist('personas_desayuno'),
                'personas_almuerzo': request.form.getlist('personas_almuerzo'),
                'personas_merienda': request.form.getlist('personas_merienda'),
                'personas_cena': request.form.getlist('personas_cena')
            }

            validar_crear_pedido(datos)
            servicio.crear_pedido(datos)
            flash("Pedido creado exitosamente.", "success")
            logger.info("Pedido creado exitosamente por el usuario %s", session.get('user_id'))
            return redirect(url_for("pedidos.crear_pedido"))
    
    except ValueError as ve:
        flash(str(ve))
        logger.warning("Error de validación al crear pedido: %s", str(ve))
        return render_template("pedidos/crear_pedido.html", datos_ingresados=datos)   
    except Exception as e:
        flash(str(e))
        logger.error("Error al crear pedido: %s", str(e))
        return redirect(url_for('pedidos.listar_usuarios'))

