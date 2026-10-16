from src.core.servicios.servicio_entregas import servicio_entregas
from src.core.servicios.servicio_personal import ServicioPersonal
from src.core.servicios.servicio_tipo_comida import ServicioTipoComida
from src.core.servicios.servicio_menu import ServicioMenu
from src.core.servicios.servicio_sectores import ServicioSector
from src.core.servicios.servicio_usuarios import servicio_usuarios
from src.core.servicios.servicio_solicitudes import ServicioSolicitud
from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity, BadRequest
from datetime import date

CAMPOS_NECESARIOS = ("personas", "id_tipo_comida", "id_menu", "id_responsable", "usuario_que_entrega", "id_sector")
AUTORIZADO = "autorizado"

class validador_entrega:
    def validar_entrega(id_entrega):
        if not servicio_entregas.existe_entrega(id_entrega):
            raise NotFound(f"No existe la entrega con id {id_entrega}")

    # def validar_filtros(filtros:dict):

    def validar_campos(datos:dict):
        errores=[]
        if (any(not datos.get(campo) for campo in CAMPOS_NECESARIOS)):
            errores.append("error: todos los campos deben ser completaos")
            raise UnprocessableEntity(errores)
        if not isinstance(datos["personas"], list) or len(set(datos["personas"])) != len(datos["personas"]):
            raise UnprocessableEntity(["error: las personas deben ser una lista sin ids repetidos"])
        for persona_id in datos["personas"]:
            if ServicioPersonal.get_personal_by_id(persona_id) is None:
                errores.append(f"error: no existe el personal con id {persona_id} (solicitud de retiro)")
               
        if ServicioPersonal.get_personal_by_id(datos["id_responsable"]) is None:
            errores.append(f"error: no existe un personal con id {datos['id_responsable']} (responsable a retirar)")
        
        if servicio_usuarios.obtener_usuario_id(datos["usuario_que_entrega"]) is None:
            errores.append(f"error: no existe un usuario con id {datos['usuario_que_entrega']}")
        
        if ServicioTipoComida.get_tipo_de_comida_by_id(datos["id_tipo_comida"]) is None:
            errores.append(f"error: no existe un tipo de comida con id {datos["id_tipo_comida"]}")
    
        if ServicioMenu.get_menu_id(datos["id_menu"]) is None:
            errores.append(f"error: no existe un menu con id {datos["id_menu"]}")
        
        if ServicioSector.get_sector_by_id(datos["id_sector"]) is None:
            errores.append(f"error: no existe un sector con id {datos['id_sector']}")
        
        if errores:
            raise UnprocessableEntity(errores)

    def validar_autorizaciones(datos):
        personas = datos["personas"]
        for persona_id in personas:
            solicitud = ServicioSolicitud.obtener_solicitud_filtrada(persona_id,datos)
            # TODO chequear campo
            # chequeo que exista y este autorizada
            if solicitud is None or (solicitud.estado.nombre.lower()!=AUTORIZADO):
                raise BadRequest(
                    f"error: la persona {ServicioPersonal.get_personal_by_id(persona_id).dni} no tiene una solicitud autorizada"
                    )

    def validar_no_entregadas(datos):
        personas = datos["personas"]
        for persona_id in personas:
            solicitud = ServicioSolicitud.obtener_solicitud_filtrada(persona_id,datos)
            if solicitud.id_entrega is not None:
                raise Conflict(
                    f"error: la persona {ServicioPersonal.get_personal_by_id(persona_id).dni} ya retiró su comida"
                    )

            
    # si quiero validar crear una entrega, tengo que validar
    # 
    # Encontrar para cada persona:
    # una solicitud con 
    # id_personal=persona.id_personal, 
    # fecha_para_retiro=fecha_hoy, ?
    # id_tipo_comida=entrega.id_tipo_comida, 
    # id_menu = entrega.id_menu
    # chequear cuantas horas pasaron ? dejar que lo manejen ellos ? 
    # id_entrega = None para saber que no fue entregada
    # estado(mapeado) = Autorizado
    # id_sector= entrega.id_sector

    # una vez hecha la entrega, tengo que marcar las solicitudes como entregadas