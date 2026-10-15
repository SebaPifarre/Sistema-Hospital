import math
from flask import Blueprint, request, jsonify
from datetime import date
from src.core.servicios.paginacion_service import Paginacion_Service
from src.core.servicios.consultas_comidas_service import ComidasService
from src.core.servicios.servicio_sectores import ServicioSector
from src.core.servicios.servicio_tipo_comida import ServicioTipoComida
from src.core.modelos.schema.consulta_comida import PaginatedComidasSchema
from src.core.validaciones.validador_comidas import validar_id
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.servicios_related.solicitudes import Solicitud
from sqlalchemy.exc import SQLAlchemyError
from src.web.api.auth import requiere_permiso_api
bp=Blueprint("api_consultas_comidas", __name__, url_prefix="/api/authorized-meals")


paginacion=Paginacion_Service()
servicio= ComidasService()


POR_PAGINA = paginacion.obtener_paginacion()


@bp.get('/')
@requiere_permiso_api('comida_show')
def consultar_comidas():
    fecha = request.args.get('fecha')
    dni = request.args.get('dni')
    nya = request.args.get('nya')
    sector = request.args.get('sector')
    tipo_comida = request.args.get('tipo_comida')
    pagina = max(request.args.get("pagina", 1, type=int), 1)

    if not any([fecha, dni, nya, sector, tipo_comida]):
        raise ValueError({"error": "Debe proporcionar al menos un parámetro de búsqueda para evitar sobrecargar el sistema."})

    
    resultados, total = servicio.buscar_autorizadas(fecha, dni, nya, sector, tipo_comida, pagina, POR_PAGINA)
    paginas = max(math.ceil(total / POR_PAGINA), 1)
    # Formatear la salida
    items_formateados = []
    for Solicitud, Personal in resultados:
        items_formateados.append({
            "fecha_retiro": Solicitud.fecha_para_retiro, # O fecha_para_retiro según tu modelo
            "tipo_comida": Solicitud.id_tipo_comida, # O el objeto si hiciste join
            "estado": 'autorizado',
            "ya_entregada": Solicitud.id_entrega is not None,
            "persona": {
                "dni": Personal.dni,
                "nombre": Personal.nombre,
                "apellido": Personal.apellido,
                "sector_id": Personal.sector_id
            }
        })

        # Prepara el diccionario global que exige `PaginatedComidasSchema`
    datos_a_serializar = {
         "total_registros": total,
         "pagina_actual": pagina,
         "por_pagina": POR_PAGINA,
         "total_paginas": paginas,
         "items": items_formateados
        }

        # Instancia el esquema y serializa con .dump()
    schema = PaginatedComidasSchema()
    resultado_json = schema.dump(datos_a_serializar)

    return jsonify(resultado_json), 200


@bp.get('/sectores')
@requiere_permiso_api('comida_index')
def listar_sectores():
    sectores = ServicioSector.get_all_sectores()
    resultado = [{ "nombre": s.nombre} for s in sectores]
    return jsonify(resultado), 200
 

@bp.get('/tipos-comida')
@requiere_permiso_api('comida_index')
def listar_tipos_comida():
    tipos = ServicioTipoComida.get_all_tipos_de_comida()
    resultado = [{ "nombre": t.tpo} for t in tipos]
    return jsonify(resultado), 200
  
@bp.get('/<int:dni>')
@requiere_permiso_api('comida_show')
def buscar_por_dni(person_id):
    fecha = request.args.get('fecha')
    if not fecha:
         fecha=date.today()
    validar_id(person_id)
    resultado= servicio.listar_comida_por_id_fecha(person_id,fecha)
    return jsonify(resultado), 200

@bp.errorhandler(ValueError) 
def error_datos(error):
    return jsonify({"error": str(error)}), 400

@bp.errorhandler(SQLAlchemyError)
def error_bbdd(error):
    return jsonify(error=f"Error al conectarse con la base de datos: {str(error)}"), 500

@bp.errorhandler(Exception) 
def error_inesperado(error): 
    return jsonify(error=f"Error en el sistema: {str(error)}"), 500