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

            query.filter(func.lower(Estado.nombre) == estado.lower())

        
        # Filtrar c rango de fechas.
        if inicio is not None:
            query = query.filter(
                Pedido.fecha_fin >= inicio
            )
        
        if fin is not None:
            query = query.filter(
                Pedido.fecha_inicio <= inicio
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


    def _serializar_pedido(pedido):
        pass


    def puede_operar(self, user_id: int) -> bool:
        user = db.session.get(Usuario, user_id)

        if user is None:
            raise ValueError(f"Usuario con id {user_id} no encontrado.")

        return user.tipo_usuario.nombre.casefold() == "servicio de alimentación"
         
        