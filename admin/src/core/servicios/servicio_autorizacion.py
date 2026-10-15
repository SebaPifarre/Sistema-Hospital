from collections import defaultdict
from datetime import date, timedelta
from sqlalchemy import func, select
from src.core.database import db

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


class ServicioAutorizacion: 
    
    # La idea es ir armando consultas dinámicas, 
    # osea -> solo agregamos un filtro cdo el user lo proporciona.
    def listar_pedidos(self, inicio, fin, estado, tipo_comida, tipo_menu, sector, pagina, por_pagina):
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
        query = db.session.query(Pedido)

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
        if tipo_comida is not None or tipo_menu is not None:

            subquery = db.session.query(Solicitud.id_pedido)

            if tipo_comida is not None: 
                subquery = subquery.filter(
                    Solicitud.id_tipo_comida == tipo_comida
                )

            if tipo_menu is not None: 
                subquery = subquery.filter(
                    Solicitud.id_menu == tipo_menu
                )
            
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
            
            tipo_comida = solicitud.tipo_comida.tipo.strip().casefold() # .strip().casefold() para normalizar un texto antes de compararlo, evitando problemas con espacios y mayúsculas.
            estado_solicitud = solicitud.estado.nombre.strip().casefold()

            cantidades_pedidas[tipo_comida] += 1

            if estado_solicitud == "autorizado":
                cantidades_autorizadas[tipo_comida] += 1

            # Serializo cada solicitud.
            solicitudes.append({
                "solicitud_id": solicitud.id,
                "id_personal": solicitud.id_personal,
                "fecha_para_retiro": solicitud.fecha_para_retiro.isoformat(),
                "tipo_comida": solicitud.tipo_comida.tipo,
                "tipo_menu": solicitud.menu.name,
                "tipo_solicitud": solicitud.tipo_solicitud.nombre,
                "estado": solicitud.estado.nombre
            })

        # Compruebo el estado del pedido, para ver si todavía está pendiente de autorización.
        pedido_pendiente = (
            pedido.estado.nombre.casefold() == "confirmado"
        )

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

            "solicitudes": solicitudes,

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
            )
        }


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

        return user.tipo_usuario.nombre.casefold() == "servicio de alimentación"
         
        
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

        if pedido is None: 
            raise NotFound("El pedido solicitado no existe.")
        
        return self._serializar_pedido(pedido)