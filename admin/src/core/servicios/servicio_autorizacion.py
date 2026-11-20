from collections import defaultdict
from datetime import date, datetime, timedelta
from sqlalchemy import func, select, distinct
from src.core.database import db
from src.core.utils.hora_local import hoy_local
from src.core.validaciones.validador_autorizacion_pedidos import motivo_bloqueo, validar_pedido_modificable
from src.core.modelos.servicios_related.historial_autorizaciones import HistorialAutorizacion
from werkzeug.exceptions import NotFound, Conflict, Forbidden
from sqlalchemy.exc import IntegrityError

from flask import current_app # current_app permite acceder a la app flask que está ajecutándose.

from src.core.modelos.servicios_related.pedido import Pedido
from src.core.modelos.servicios_related.estados import Estado
from src.core.modelos.servicios_related.perioricidad import Periodicidad
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.servicios_related.tipos_solicitud import TipoSolicitud 
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.sector_related.cupos import Cupo
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.usuario_related.usuarios import Usuario

FILTROS_FECHAS = {
    "sector": lambda v: (Pedido.id_sector == v),
    "estado": lambda v: (func.lower(Estado.nombre) == v.casefold()),
}

class ServicioAutorizacion: 
    """
    Gestiona las operaciones de consulta y autorización de pedidos.

    Permite listar pedidos, consultar sus detalles, autorizar o rechazar
    pedidos y verificar los permisos de los usuarios del Servicio de
    Alimentación.

    También calcula las cantidades pedidas y autorizadas a partir de
    las solicitudes nominadas, agrupándolas por tipo de comida y menú.
    """
    
    # La idea es ir armando consultas dinámicas, 
    # osea -> solo agregamos un filtro cdo el user lo proporciona.
    def listar_pedidos(self, inicio, fin, estado, tipo_comida, tipo_menu, sector, condicion, pagina, por_pagina):
        """
            Obtiene un listado paginado de pedidos, aplicando los filtros de búsqueda proporcionados.

            Los filtros son opcionales y permiten buscar pedidos por rango de fechas,
            estado, tipo de comida, tipo de menú y sector.

            Args:
                inicio (date | None): Fecha inicial del período a consultar.
                fin (date | None): Fecha final del período a consultar.
                estado (str | None): Estado por el cual filtrar los pedidos.
                tipo_comida (int | None): ID del tipo de comida.
                tipo_menu (int | None): ID del menú.
                sector (int | None): ID del sector.
                pagina (int): Número de página solicitada.
                por_pagina (int): Cantidad máxima de pedidos por página.

            Returns:
                dict: Diccionario con la página actual, el total de páginas,
                la cantidad total de pedidos y la lista de pedidos serializados.

            Raises:
                ValueError: Si el estado proporcionado no es válido.
        """


        # 1ra consulta -> me traigo el pedido.
        query = db.session.query(Pedido).filter(
            Pedido.borrado_logico.is_(False)
        )

        # Filtro x estado, si se proporcionó.

        # Esto que está comentado es por si tenemos un estado borrador (en el futuro), pq en ese caso no lo querría.
        '''query = query.join(
            Estado,
            Pedido.id_estado == Estado.id
        )

        query = query.filter(
            func.lower(Estado.nombre).in_([
                "confirmado",
                "autorizado",
                "rechazado"
            ])
        )'''

        estados_validos = ["confirmado", "autorizado", "rechazado"]
        condiciones_validas = ["regular", "excepcion"]

        if condicion is not None and condicion.casefold() not in condiciones_validas:
            raise ValueError("La condición debe ser 'regular' o 'excepcion'.")

        if estado is not None: 
            if estado.casefold() not in estados_validos:
                raise ValueError("El estado proporcionado no es válido.")

            query = query.join(
                Estado, 
                Pedido.id_estado == Estado.id
            )

            query = query.filter(func.lower(Estado.nombre) == estado.lower())

        
        # Filtrar c rango de fechas.
        if inicio is not None:
            query = query.filter(
                Pedido.fecha_fin >= inicio
            )
        
        if fin is not None:
            query = query.filter(
                Pedido.fecha_inicio <= fin
            )

        # Filtro x sector.  
        if sector is not None: 
            query = query.filter(
                Pedido.id_sector == sector
            )

        # Filtro x tipo de comida y menú.
        if tipo_comida is not None or tipo_menu is not None or condicion is not None:

            subquery = db.session.query(Solicitud.id_pedido).filter(
                Solicitud.borrado_logico.is_(False)
            )

            if tipo_comida is not None: 
                subquery = subquery.filter(
                    Solicitud.id_tipo_comida == tipo_comida
                )

            if tipo_menu is not None: 
                subquery = subquery.filter(
                    Solicitud.id_menu == tipo_menu
                )

            if condicion is not None:
                subquery = subquery.join(TipoSolicitud, Solicitud.id_tipo_solicitud == TipoSolicitud.id).filter(func.lower(TipoSolicitud.nombre) == condicion.casefold())
            
            query = query.filter(
                Pedido.id.in_(subquery)
            )

        # Cuento pedidos.
        total = query.count()

        # Paginar.
        pedidos = (
            query
            .order_by(Pedido.id.asc())
            .offset((pagina - 1) * por_pagina)
            .limit(por_pagina)
            .all()
        )

        # Ahora ya armo la rta final.
        resultados = [
            self._serializar_pedido(pedido)
            for pedido in pedidos
        ]

        total_paginas = (
            total + por_pagina - 1
        ) // por_pagina

        return {
            "pagina_actual": pagina,
            "total_paginas": total_paginas,
            "total_pedidos": total,
            "pedidos": resultados
        }


    def _serializar_pedido(self, pedido: Pedido) -> dict:
        """
            Convierte un pedido en un diccionario con sus datos y solicitudes nominadas.

            Calcula las cantidades pedidas por tipo de comida contando todas las
            solicitudes, y las cantidades autorizadas contando únicamente aquellas
            cuyo estado es 'autorizado'.

            También incluye el desglose de cantidades por tipo de comida y menú.

            Si el pedido está pendiente de autorización (estado 'confirmado'),
            las cantidades autorizadas se representan con None.

            Args:
                pedido (Pedido): Objeto Pedido que se desea serializar.

            Returns:
                dict: Diccionario con los datos del pedido, sus solicitudes
                nominadas y las cantidades pedidas y autorizadas por tipo de comida.
        """

        # Inicializar contadores de cantidades pedidas.
        cantidades_pedidas = {
            "desayuno": 0,
            "almuerzo": 0,
            "merienda": 0,
            "cena": 0
        }

        # Idem de arriba pero para cantidades autorizadas.
        cantidades_autorizadas = {
            "desayuno": 0,
            "almuerzo": 0,
            "merienda": 0,
            "cena": 0
        }

        solicitudes = []

        # Recorro las solicitudes del pedido.
        for solicitud in pedido.solicitudes:

            if solicitud.borrado_logico:
                continue
            
            tipo_comida = solicitud.tipo_comida.tipo.strip().casefold() # .strip().casefold() para normalizar un texto antes de compararlo, evitando problemas con espacios y mayúsculas.
            estado_solicitud = solicitud.estado.nombre.strip().casefold()
            
            cantidades_pedidas[tipo_comida] += 1

            if estado_solicitud == "autorizado":
                cantidades_autorizadas[tipo_comida] += 1

            # Serializo cada solicitud.
            solicitudes.append({
                "solicitud_id": solicitud.id,

                "id_personal": solicitud.id_personal,
                "nombre": solicitud.personal.nombre,
                "apellido": solicitud.personal.apellido,
                "dni": solicitud.personal.dni,

                "fecha_para_retiro": solicitud.fecha_para_retiro.isoformat(),
                "tipo_comida": solicitud.tipo_comida.tipo,
                "tipo_menu": solicitud.menu.name,
                "tipo_solicitud": solicitud.tipo_solicitud.nombre,
                "estado": solicitud.estado.nombre
            })

         # Comprobar si el pedido está pendiente de autorización
        pedido_pendiente = (
            pedido.estado.nombre.strip().casefold() == "confirmado"
        )
        
         # Calcular desglose por comida y menú
        detalle = self._cantidades_por_comida_y_menu(pedido)

        return {
            "pedido_id": pedido.id,
            "fecha_inicio": pedido.fecha_inicio.isoformat(),
            "fecha_fin": (
                pedido.fecha_fin.isoformat()
                if pedido.fecha_fin is not None
                else None
            ),
            "estado": pedido.estado.nombre,
            "sector": pedido.sector.nombre,

            "motivo_rechazo": pedido.motivo_rechazo,

            "solicitudes": solicitudes,
            "ultima_modificacion": pedido.updated_at.isoformat(),
            "editable": motivo_bloqueo(pedido) is None,

            # Cantidades pedidas.
            "cant_pedido_desayuno": cantidades_pedidas["desayuno"],
            "cant_pedido_almuerzo": cantidades_pedidas["almuerzo"],
            "cant_pedido_merienda": cantidades_pedidas["merienda"],
            "cant_pedido_cena": cantidades_pedidas["cena"],

            # Cantidades autorizadas
            "cant_autorizado_desayuno": (
                None if pedido_pendiente
                else cantidades_autorizadas["desayuno"]
            ),

            "cant_autorizado_almuerzo": (
                None if pedido_pendiente
                else cantidades_autorizadas["almuerzo"]
            ),

            "cant_autorizado_merienda": (
                None if pedido_pendiente
                else cantidades_autorizadas["merienda"]
            ),

            "cant_autorizado_cena": (
                None if pedido_pendiente
                else cantidades_autorizadas["cena"]
            ),

            # Cantidades discriminadas por comida y menú
            "detalle": detalle
        }


    def _cantidades_por_comida_y_menu(self, pedido: Pedido) -> dict:
        """
            Calcula las cantidades pedidas y autorizadas de un pedido,
            agrupándolas por tipo de comida y tipo de menú.

            Args:
                pedido (Pedido): Pedido cuyas solicitudes se procesarán.

            Returns:
                dict: Cantidades pedidas y autorizadas agrupadas
                por tipo de comida y menú.
        """

        detalle = {}

        # Compruebo el estado del pedido, para ver si todavía está pendiente de autorización.
        pedido_pendiente = (
            pedido.estado.nombre.casefold() == "confirmado"
        )

        # Recorro las solicitudes del pedido.
        for solicitud in pedido.solicitudes:

            if solicitud.borrado_logico:
                continue
            
            tipo_comida = solicitud.tipo_comida.tipo.strip().casefold() # .strip().casefold() para normalizar un texto antes de compararlo, evitando problemas con espacios y mayúsculas.
            estado_solicitud = solicitud.estado.nombre.strip().casefold()
            menu = solicitud.menu.name.strip().casefold()

            # Si todavía no existe la comida en el diccionario
            if tipo_comida not in detalle:
                detalle[tipo_comida] = {}

            # same para menú.
            if menu not in detalle[tipo_comida]:
                detalle[tipo_comida][menu] = {
                    "cantidad_pedida": 0,
                    "cantidad_autorizada": 0
                }

            # Contar solicitud pedida
            detalle[tipo_comida][menu]["cantidad_pedida"] += 1

            # Contar solicitud autorizada
            if estado_solicitud == "autorizado":
                detalle[tipo_comida][menu]["cantidad_autorizada"] += 1


        # Si el pedido todavía está pendiente,
        # las cantidades autorizadas están definidas (none).
        if pedido_pendiente:
            for menus in detalle.values():
                for cantidades in menus.values():
                    cantidades["cantidad_autorizada"] = None

        return detalle


    def puede_operar(self, user_id: int) -> bool:
        """
            Verifica si un usuario tiene permisos para operar sobre las autorizaciones.

            Un usuario puede realizar operaciones de autorización únicamente si
            pertenece al Servicio de Alimentación.

            Args:
                user_id (int): ID del usuario que se desea verificar.

            Returns:
                bool: True si el usuario pertenece al Servicio de Alimentación;
                False si no pertenece.

            Raises:
                ValueError: Si no existe un usuario con el ID proporcionado.
        """

        user = db.session.get(Usuario, user_id)

        if user is None:
            raise ValueError(f"Usuario con id {user_id} no encontrado.")

        return user.tipo_usuario.rol.casefold() == "servicio alimentación"
        
    
    def obtener_detalle(self, pedido_id: int) -> dict:
        """
            Obtiene el detalle de un pedido para su autorización.

            Args:
                pedido_id (int): Identificador del pedido.

            Returns:
                dict: Datos del pedido y sus solicitudes nominadas.

            Raises:
                NotFound: Si el pedido no existe.
        """

        # Busco el pedido x su clave primaria.
        pedido = db.session.get(Pedido, pedido_id)

        if pedido is None or pedido.borrado_logico: 
            raise NotFound("El pedido solicitado no existe.")
        
        return self._serializar_pedido(pedido)
    


    def autorizar_pedido(self, pedido_id: int, solicitudes_recibidas: list, ultima_modificacion, usuario_id: int) -> dict:
        """
            Autoriza un pedido o corrige una autorización anterior,
            actualizando individualmente sus solicitudes.

            Cada solicitud que cambia de estado queda registrada en el historial
            con el usuario, la fecha y hora, y su estado anterior.
            Las cantidades pedidas no se modifican.

            Args:
                pedido_id (int): Identificador del pedido.
                solicitudes_recibidas (list): Lista de solicitudes con su ID
                    y la decisión de autorización correspondiente.
                ultima_modificacion (datetime): Fecha y hora de la última modificación
                    del pedido que tenía el cliente cuando lo abrió.
                usuario_id (int): ID del usuario que autoriza.

            Returns:
                dict: Pedido actualizado con sus solicitudes y cantidades.

            Raises:
                NotFound: Si el pedido no existe.
                Conflict: Si el pedido es de un día anterior, fue rechazado,
                    tiene comidas entregadas o cambió desde que se abrió.
                ValueError: Si las solicitudes no corresponden al pedido
                    o no se informa una decisión para todas ellas.
        """

        # Busco el pedido
        pedido = db.session.execute(
                select(Pedido)
                .where(Pedido.id == pedido_id)
                .with_for_update()
            ).scalar_one_or_none()

        if pedido is None or pedido.borrado_logico:
            raise NotFound("El pedido solicitado no existe.")
        
        validar_pedido_modificable(pedido, ultima_modificacion)
        # Busco los datos necesarios.

        # Me tengo que guardar los ids de los estados. Para eso: 
        estados = (
            db.session.query(Estado)
            .filter(
                func.lower(Estado.nombre).in_([
                    "autorizado",
                    "rechazado"
                ])
            ).all()
        )

        mapa_estados = {
            estado.nombre.casefold(): estado.id
            for estado in estados
        }

        if not {"autorizado", "rechazado"}.issubset(mapa_estados):
            raise RuntimeError("No están configurados los estados necesarios.")
        
        # Obtengo las solicitudes originales del pedido:
        solicitudes_originales = {
            solicitud.id: solicitud
            for solicitud in pedido.solicitudes
            if not solicitud.borrado_logico
        }

        ids_originales = set(solicitudes_originales.keys())

        ids_recibidos = {
            solicitud["solicitud_id"]
            for solicitud in solicitudes_recibidas
        }

        # Chequeo que las solis pertenezcan al pedido.
        if not ids_recibidos.issubset(ids_originales):
            raise ValueError("Se intentó operar sobre una solicitud que no pertenece al pedido.")
        
        # Check que se haya decidido sobre todas las solicitudes.
        if ids_recibidos != ids_originales:
            raise ValueError("Debe indicar una decisión para todas las solicitudes del pedido.")
        
        try:
            for solicitud_recibida in solicitudes_recibidas:

                solicitud = solicitudes_originales[solicitud_recibida["solicitud_id"]]

                nuevo_estado = mapa_estados["autorizado" if solicitud_recibida["autorizada"] else "rechazado"]

                if (solicitud.id_estado != nuevo_estado):
                    db.session.add(HistorialAutorizacion(id_solicitud=solicitud.id, id_usuario=usuario_id, id_estado_anterior=solicitud.id_estado, id_estado_nuevo=nuevo_estado))
                    solicitud.id_estado = nuevo_estado

            # Actualizo el estado gral del pedido.
            pedido.id_estado = mapa_estados["autorizado"]
            pedido.updated_at = func.now()
            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        # Retorno el pedido actualizado.
        return self.obtener_detalle(pedido_id)
    

    def rechazar_pedido(self, pedido_id: int, motivo_rechazo: str) -> dict:
        """
            Rechaza completamente un pedido y todas sus solicitudes nominadas.

            Args:
                pedido_id (int): Identificador del pedido.
                motivo_rechazo (str): Motivo del rechazo.

            Returns:
                dict: Pedido actualizado con sus solicitudes y cantidades.

            Raises:
                NotFound: Si el pedido no existe.
                Conflict: Si el pedido ya fue autorizado o rechazado.
        """

        try:
            # Busco y bloqueo el pedido.
            pedido = db.session.execute(
                select(Pedido)
                .where(Pedido.id == pedido_id)
                .with_for_update()
            ).scalar_one_or_none()

            if pedido is None or pedido.borrado_logico: 
                raise NotFound("El pedido solicitado no existe.")
            
            fecha_pedido = pedido.fecha_inicio

            if isinstance(fecha_pedido, datetime):
                fecha_pedido = fecha_pedido.date()
            
            if fecha_pedido < hoy_local():
                raise Conflict(
                    "No se pueden rechazar pedidos de días anteriores."
                )

            if pedido.estado.nombre.casefold() != "confirmado":
                raise Conflict("El pedido ya fue autorizado o rechazado.")
        
            # Me traigo el estado rechazado.
            estado_rechazado =  (
                db.session.query(Estado)
                .filter(
                    func.lower(Estado.nombre) == "rechazado"
                )
                .first()
            )

            if estado_rechazado is None:
                raise RuntimeError(
                    "El estado rechazado no está configurado."
                )
            
            # Rechazo todas las solicitudes: 
            for solicitud in pedido.solicitudes:
                if solicitud.borrado_logico:
                    continue

                solicitud.id_estado = estado_rechazado.id

            # Rechazo el pedido: 
            pedido.id_estado = estado_rechazado.id

            # Guardo el motivo: 
            pedido.motivo_rechazo = motivo_rechazo

            db.session.commit()

        except Exception: 
            db.session.rollback()
            raise

        # Retorno el pedido actualizado.
        return self.obtener_detalle(pedido_id)

    def fechas_con_pedidos(self, inicio, fin, criterios) -> list:
        """
            Devuelve las fechas del rango que tienen pedidos, con la cantidad de
            pedidos pendientes, autorizados y rechazados de cada una.

            Se usa para marcar en el calendario los días con datos. Las fechas
            salen de las solicitudes (fecha_para_retiro), así que un pedido que
            abarca varios días aparece en cada uno de ellos.

            Args:
                inicio (date): Primera fecha del rango.
                fin (date): Última fecha del rango.
                criterios (dict): filtros "sector" y "estado"; los que valen None se ignoran.

            Returns:
                list: [{"fecha", "pendientes", "autorizados", "rechazados"}, ...]
                ordenado por fecha. Las fechas sin pedidos no aparecen.

            Raises:
                ValueError: Si el estado no es válido.
        """
        fecha = func.date(Solicitud.fecha_para_retiro)
        nombre_estado = func.lower(Estado.nombre)

        condiciones = [
            Solicitud.borrado_logico.is_(False),
            Pedido.borrado_logico.is_(False),
            fecha >= inicio,
            fecha <= fin,
        ]
        for criterio, valor in criterios.items():
            if valor is not None and criterio in FILTROS_FECHAS:
                condiciones.append(FILTROS_FECHAS[criterio](valor))

        consulta = (
            select(
                fecha.label("fecha"),
                func.count(distinct(Pedido.id)).filter(nombre_estado == "confirmado").label("pendientes"),
                func.count(distinct(Pedido.id)).filter(nombre_estado == "autorizado").label("autorizados"),
                func.count(distinct(Pedido.id)).filter(nombre_estado == "rechazado").label("rechazados"),
            )
            .select_from(Solicitud)
            .join(Pedido, Solicitud.id_pedido == Pedido.id)
            .join(Estado, Pedido.id_estado == Estado.id)
            .where(*condiciones)
            .group_by(fecha)
            .order_by(fecha)
        )

        res = [{
                    "fecha": str(fila.fecha),
                    "pendientes": fila.pendientes,
                    "autorizados": fila.autorizados,
                    "rechazados": fila.rechazados,
                }
                for fila in db.session.execute(consulta)
        ]

        return res