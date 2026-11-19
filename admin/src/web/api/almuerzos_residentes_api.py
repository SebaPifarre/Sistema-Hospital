from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.exceptions import HTTPException

from src.web.api.auth import requiere_permiso_api
from src.core.validaciones.validador_almuerzos_residentes import validar_generacion
from src.core.servicios.servicio_almuerzos_residentes import ServicioAlmuerzosResidentes


bp = Blueprint("api_almuerzos_residentes", __name__, url_prefix="/resident-lunches")

servicio = ServicioAlmuerzosResidentes()


@bp.post("")
@requiere_permiso_api("almuerzo_residente_new")
def generar_almuerzos():
    """
    Genera los almuerzos de los residentes para una fecha o rango de fechas.

    Recibe fecha_inicio, fecha_fin (opcional) y excluir (opcional, lista de
    ids de personas). Crea o completa el pedido diario del sector Residentes
    con un almuerzo ya autorizado por cada residente activo, omitiendo a los
    excluidos y a quienes ya tengan el almuerzo de esa fecha.

    Returns:
        Response: Respuesta JSON con la cantidad de almuerzos generados y
        el listado de omitidos con su motivo (200), o un mensaje de error
        (400, 401, 403 o 500).
    """

    try:
        datos = validar_generacion(request.get_json(silent=True))

        resultado = servicio.generar(
            usuario_id=g.usuario.id,
            inicio=datos["inicio"],
            fin=datos["fin"],
            excluir=datos["excluir"],
        )

        return jsonify(resultado), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except HTTPException as e:
        return jsonify({"error": e.description}), e.code

    except Exception:
        current_app.logger.exception(
            "Error inesperado al generar los almuerzos de residentes. Usuario: %s",
            g.usuario.id,
        )

        return jsonify({"error": "Ocurrió un error interno al generar los almuerzos."}), 500
