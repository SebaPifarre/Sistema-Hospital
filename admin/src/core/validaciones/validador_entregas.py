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
    """
    Agrupa las validaciones para consultar y registrar entregas.
    """

    def validar_entrega(id_entrega):
        """
        Valida que exista la entrega solicitada.

        Args:
            id_entrega (int): Identificador de la entrega.

        Raises:
            NotFound: Si no existe una entrega con ese identificador.
        """
        if not servicio_entregas.existe_entrega(id_entrega):
            raise NotFound(f"No existe la entrega con id {id_entrega}")

    # def validar_filtros(filtros:dict):

    def validar_campos(datos:dict):
        """
        Valida los campos recibidos para registrar una entrega.

        Comprueba que estén todos los campos obligatorios, que las personas
        sean una lista sin identificadores repetidos y que existan el personal,
        el responsable, el usuario, el tipo de comida, el menú y el sector indicados.

        Args:
            datos (dict): Datos de la entrega recibidos en el cuerpo JSON.

        Raises:
            UnprocessableEntity: Si falta algún campo, las personas tienen un
            formato inválido o alguno de los identificadores no existe.
        """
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
        """
        Valida que cada persona de la entrega tenga una solicitud nominada autorizada.

        Busca la solicitud de cada persona que coincida con la fecha, el tipo
        de comida, el menú y el sector de la entrega.

        Args:
            datos (dict): Datos de la entrega ya validados por validar_campos.

        Raises:
            BadRequest: Si alguna persona no tiene una solicitud autorizada.
        """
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
        """
        Valida que ninguna persona de la entrega haya retirado ya su comida.

        Args:
            datos (dict): Datos de la entrega ya validados por validar_autorizaciones.

        Raises:
            Conflict: Si la solicitud de alguna persona ya tiene una entrega asociada.

        Notes:
            Debe llamarse después de validar_autorizaciones, ya que supone
            que cada persona tiene una solicitud nominada.
        """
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