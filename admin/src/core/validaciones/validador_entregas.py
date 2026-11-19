from src.core.servicios.servicio_entregas import servicio_entregas
from src.core.servicios.servicio_personal import ServicioPersonal
from src.core.servicios.servicio_tipo_comida import ServicioTipoComida
from src.core.servicios.servicio_menu import ServicioMenu
from src.core.servicios.servicio_sectores import ServicioSector
from src.core.servicios.servicio_usuarios import servicio_usuarios
from src.core.servicios.servicio_solicitudes import ServicioSolicitud
from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity, BadRequest, Forbidden
from datetime import date, datetime
from zoneinfo import ZoneInfo
from flask import current_app
import re

CAMPOS_NECESARIOS = ("personas", "id_tipo_comida", "usuario_que_entrega")
AUTORIZADO = "autorizado"
DNI_RE = re.compile(r"^\d{7,8}$")


def con_personas_afectadas(error, afectadas):
    """
    Adjunta a un error las personas afectadas, para que la API las informe una por una.

    Args:
        error (HTTPException): El error que se va a lanzar (400 o 409).
        afectadas (list[dict]): Una entrada {"person_id", "mensaje"} por cada persona con problemas.

    Returns:
        HTTPException: El mismo error, con el atributo personas_afectadas.
    """
    error.personas_afectadas = afectadas
    return error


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

    def validar_anulable(entrega, usuario):
        """
        Valida que una entrega se pueda anular.

        Solo la puede anular quien la registró, el mismo día y mientras no esté anulada.

        Args:
            entrega (Entrega): La entrega que se quiere anular.
            usuario (Usuario): El usuario que pide anularla.

        Raises:
            Forbidden: Si la entrega la registró otro usuario.
            Conflict: Si ya estaba anulada o si no es de hoy.
        """
        if entrega.usuario_que_entrega != usuario.id:
            raise Forbidden("Solo quien registró la entrega puede anularla.")
        if entrega.anulada:
            raise Conflict("La entrega ya fue anulada.")
        zona = ZoneInfo("America/Argentina/Buenos_Aires")
        if entrega.created_at.astimezone(zona).date() != datetime.now(zona).date():
            raise Conflict("Solo se pueden anular las entregas de hoy.")

    def validar_anulable(entrega, usuario):
        """
        Valida que una entrega se pueda anular.

        Solo la puede anular quien la registró, el mismo día y mientras no esté anulada.

        Args:
            entrega (Entrega): La entrega que se quiere anular.
            usuario (Usuario): El usuario que pide anularla.

        Raises:
            Forbidden: Si la entrega la registró otro usuario.
            Conflict: Si ya estaba anulada o si no es de hoy.
        """
        if entrega.usuario_que_entrega != usuario.id:
            raise Forbidden("Solo quien registró la entrega puede anularla.")
        if entrega.anulada:
            raise Conflict("La entrega ya fue anulada.")
        zona = ZoneInfo("America/Argentina/Buenos_Aires")
        if entrega.created_at.astimezone(zona).date() != datetime.now(zona).date():
            raise Conflict("Solo se pueden anular las entregas de hoy.")


    def validar_campos(datos:dict):
        """
        Valida los campos recibidos para registrar una entrega.

        Comprueba que estén todos los campos obligatorios, que las personas
        sean una lista sin identificadores repetidos y que existan el personal,
        el responsable, el usuario y el tipo de comida indicados.

        Args:
            datos (dict): Datos de la entrega recibidos en el cuerpo JSON.

        Raises:
            UnprocessableEntity: Si falta algún campo, las personas tienen un
            formato inválido o alguno de los identificadores no existe.
        """
        errores=[]
        if (any(not datos.get(campo) for campo in CAMPOS_NECESARIOS)):
            errores.append("error: todos los campos deben ser completados")
            raise UnprocessableEntity(errores)
        personas = datos["personas"]
        if (not isinstance(personas, list)
                or not all(isinstance(p, int) and not isinstance(p, bool) for p in personas)
                or len(set(personas)) != len(personas)):
            raise UnprocessableEntity(["error: las personas deben ser una lista de ids enteros sin repetidos"])
        maximo = current_app.config.get("MAX_PERSONAS_POR_ENTREGA", 20)
        if len(personas) > maximo:
            raise BadRequest(f"error: una entrega puede incluir hasta {maximo} personas")
        for persona_id in datos["personas"]:
            if ServicioPersonal.get_personal_by_id(persona_id) is None:
                errores.append(f"error: no existe el personal con id {persona_id} (solicitud de retiro)")

        # ahora el responsable se valida aparte     
        # if ServicioPersonal.get_personal_by_id(datos["id_responsable"]) is None:
        #    errores.append(f"error: no existe un personal con id {datos['id_responsable']} (responsable a retirar)")
        
        if servicio_usuarios.obtener_usuario_id(datos["usuario_que_entrega"]) is None:
            errores.append(f"error: no existe un usuario con id {datos['usuario_que_entrega']}")
        
        if ServicioTipoComida.get_tipo_de_comida_by_id(datos["id_tipo_comida"]) is None:
            errores.append(f"error: no existe un tipo de comida con id {datos['id_tipo_comida']}")

        if errores:
            raise UnprocessableEntity(errores)

    def validar_responsable(datos):
        """
            Valida el responsable recibido para registrar una entrega.
    
            Comprueba que se haya cargado un id de personal válido o un nombre, apellido
            y DNI de la persona que retira. También comprueba que no se hayan cargado ambos
    
            Args:
                datos (dict): Datos de la entrega recibidos en el cuerpo JSON.
    
            Raises:
                BadRequest: Si faltan datos o el formato es inválido.
            """
        personas = datos["personas"]
        resp = datos.get("responsable", None)

        if resp is None or resp == {}:    # sin responsable (o vacio)
            if len(personas) > 1:
                raise BadRequest("El responsable es obligatorio si hay más de una persona.")
            datos["id_responsable"] = personas[0]    # por defecto, la única persona
            return
        if not isinstance(resp, dict):
            raise BadRequest("'responsable' debe ser un objeto.")

        tiene_id = "person_id" in resp
        tiene_tercero = any(k in resp for k in ("dni", "nombre", "apellido"))
        if tiene_id and tiene_tercero:
            raise BadRequest("Indicá personal o tercero responsable de la entrega, pero no ambos.")
        if not tiene_id and not tiene_tercero:
            raise BadRequest("El responsable debe tener 'person_id' o 'dni', 'nombre' y 'apellido'.")

        if tiene_id:
            if resp["person_id"] not in personas:
                raise BadRequest("El responsable debe estar entre las personas de la entrega.")
            datos["id_responsable"] = resp["person_id"]
        else:
            dni = str(resp.get("dni", "")).strip()
            nombre = str(resp.get("nombre", "")).strip()
            apellido = str(resp.get("apellido", "")).strip()
    
            if not nombre or not apellido or not dni:
                raise BadRequest("Nombre, apellido, y DNI del tercero son obligatorios.")
            if not DNI_RE.match(dni):
                raise BadRequest("DNI inválido.")
            datos.update(responsable_dni=dni, responsable_nombre=nombre, responsable_apellido=apellido)


    def validar_autorizaciones(datos):
        """
        Valida que cada persona de la entrega tenga una solicitud nominada autorizada.

        Busca la solicitud de cada persona que coincida con la fecha y el tipo
        de comida de la entrega.

        Args:
            datos (dict): Datos de la entrega ya validados por validar_campos.

        Raises:
            BadRequest: Si alguna persona no tiene una solicitud autorizada.
        """
        personas = datos["personas"]
        errores=[]
        afectadas = []
        # el tipo de comida es el mismo para toda la entrega: lo busco una sola vez
        tipo_comida = ServicioTipoComida.get_tipo_de_comida_by_id(datos["id_tipo_comida"]).tipo
        for persona_id in personas:
            solicitud = ServicioSolicitud.obtener_solicitud_filtrada(persona_id,datos)
            # chequeo que exista y este autorizada
            if solicitud is None or (solicitud.estado.nombre.lower()!=AUTORIZADO):
                mensaje = f"error: la persona {ServicioPersonal.get_personal_by_id(persona_id).dni} no tiene una solicitud autorizada para {tipo_comida}. "
                errores.append(mensaje)
                afectadas.append({"person_id": persona_id, "mensaje": mensaje.strip()})
        if(len(errores) > 0):
            raise con_personas_afectadas(BadRequest(errores), afectadas)
        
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
        errores = []
        afectadas = []
        for persona_id in personas:
            solicitud = ServicioSolicitud.obtener_solicitud_filtrada(persona_id,datos)
            if solicitud.id_entrega is not None:
                mensaje = f"error: la persona {ServicioPersonal.get_personal_by_id(persona_id).dni} ya retiró su comida para {solicitud.tipo_comida.tipo}. "
                errores.append(mensaje)
                afectadas.append({"person_id": persona_id, "mensaje": mensaje.strip()})
        if(len(errores) > 0):
            raise con_personas_afectadas(Conflict(errores), afectadas)
