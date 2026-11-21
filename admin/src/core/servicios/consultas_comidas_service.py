from src.core.database import db
from src.core.utils.busqueda_texto import contiene_sin_tildes
from datetime import datetime
from sqlalchemy import select, or_, func 
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.servicios_related.estados import Estado
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida

class ComidasService:
    """
    Consultas de solicitudes de comidas del personal del hospital.

    Permite listar solicitudes con filtros, contar comidas autorizadas pendientes
    de entrega por sector y consultar las comidas autorizadas de una persona.
    """
    def buscar_autorizadas(self, fecha_desde, fecha_hasta, dni, nya, sector, tipo_comida, pagina:int, por_page:int, formato ):
        """
        Busca solicitudes autorizadas aplicando filtros y paginación.

        Es una envoltura de `buscar_solicitudes` que limita los resultados al estado
        `autorizado`. Los argumentos y el valor de retorno son los mismos.

        Args:
            fecha_desde (date | str | None): Inicio inclusivo del rango de retiro,
                en formato `AAAA-MM-DD` si se pasa como texto.
            fecha_hasta (date | str | None): Fin inclusivo del rango de retiro,
                en formato `AAAA-MM-DD` si se pasa como texto.
            dni (int | None): DNI exacto de la persona, o un valor falso para omitirlo.
            nya (str | None): Texto parcial para buscar en nombre o apellido.
            sector (int | None): ID del sector, o un valor falso para omitirlo.
            tipo_comida (int | None): ID del tipo de comida, o un valor falso para omitirlo.
            pagina (int): Número de página, empezando en 1.
            por_page (int): Cantidad de filas por página.
            formato (str): `json` pagina los resultados; otros formatos devuelven
                todas las filas.

        Returns:
            tuple[list[Row], int]: Filas `(Solicitud, Personal)` y cantidad total
            coincidente antes de paginar.
        """
        return self.buscar_solicitudes(("autorizado",), fecha_desde, fecha_hasta, dni, nya, sector,
                                       tipo_comida, pagina, por_page, formato)

    def buscar_solicitudes(self, estados, fecha_desde, fecha_hasta, dni, nya, sector, tipo_comida, pagina:int, por_page:int, formato="json"):
        """
        Busca solicitudes activas, opcionalmente limitadas a los estados indicados.

        Aplica los filtros recibidos. El rango de fechas solo se aplica cuando se
        proporcionan ambos extremos. La paginación se aplica únicamente cuando
        `formato.lower()` es `json`.

        Args:
            estados (tuple[str] | None): Nombres en minúscula de los estados a
                incluir. Un valor falso, como `None` o una tupla vacía, no filtra
                por estado.
            fecha_desde (date | str | None): Fecha inicial inclusiva de retiro.
                Los textos deben tener formato `AAAA-MM-DD`.
            fecha_hasta (date | str | None): Fecha final inclusiva de retiro.
                Los textos deben tener formato `AAAA-MM-DD`.
            dni (int | None): DNI exacto; un valor falso omite el filtro.
            nya (str | None): Texto parcial buscado en nombre o apellido, sin
                distinguir mayúsculas ni tildes.
            sector (int | None): ID del sector; un valor falso omite el filtro.
            tipo_comida (int | None): ID del tipo de comida; un valor falso omite
                el filtro.
            pagina (int): Número de página, empezando en 1.
            por_page (int): Cantidad máxima de filas por página.
            formato (str): Si es `json` (sin distinguir mayúsculas), pagina las
                filas. Cualquier otro valor devuelve todas las filas.

        Returns:
            tuple[list[Row], int]: El primer elemento contiene filas `(Solicitud,
            Personal)`; el segundo es la cantidad total coincidente antes de
            paginar.
        """
        query = select(Solicitud, Personal).join(Personal, Solicitud.id_personal == Personal.id).join(Estado, Solicitud.id_estado == Estado.id).join(Sector, Solicitud.id_sector == Sector.id).where(Solicitud.borrado_logico == False)
        if estados:
            query = query.where(func.lower(Estado.nombre).in_(estados))

        if fecha_desde and fecha_hasta:
            if isinstance(fecha_desde, str):
                fecha_desde = datetime.strptime(fecha_desde, '%Y-%m-%d').date()
            if isinstance(fecha_hasta, str):
                fecha_hasta = datetime.strptime(fecha_hasta, '%Y-%m-%d').date()
            query = query.where(Solicitud.fecha_para_retiro >= fecha_desde, Solicitud.fecha_para_retiro <= fecha_hasta)
        if dni:
            query = query.where(Personal.dni == dni)
        if nya:
            # parcial e insensible a mayúsculas y a tildes
            query = query.where(or_(contiene_sin_tildes(Personal.nombre, nya), contiene_sin_tildes(Personal.apellido, nya)))
        if sector:
            query = query.where(Solicitud.id_sector == sector)
        if tipo_comida:
            query = query.where(Solicitud.id_tipo_comida == tipo_comida)

        # Convierto la consulta en una subconsulta para contar cuántas filas devuelve en total        
        subquery = query.subquery()
        count_stmt = select(func.count()).select_from(subquery)
        total = db.session.scalar(count_stmt) or 0
        # Solo se pagina el JSON; el CSV exporta todos los resultados.
        if formato.lower() == "json":
            query = query.offset((pagina - 1) * por_page).limit(por_page)
        resultados = db.session.execute(query).all()
        return resultados, total
    
    def pendientes_por_sector(self, fecha, tipo_comida):
        """
        Cuenta por sector las solicitudes autorizadas que todavía no se entregaron.

        Lo usa el kiosco del Sector Comedor para ofrecer primero los sectores con más
        comidas pendientes.

        Args:
            fecha (date): Fecha exacta de retiro a consultar.
            tipo_comida (int): Identificador del tipo de comida.

        Returns:
            list[dict]: Diccionarios con las claves `id`, `nombre` y `pendientes`,
            ordenados por cantidad descendente y luego por nombre. Solo aparecen
            sectores con al menos una solicitud pendiente.
        """
        consulta = (
            select(Sector.id, Sector.nombre, func.count())
            .select_from(Solicitud)
            .join(Sector, Solicitud.id_sector == Sector.id)
            .join(Estado, Solicitud.id_estado == Estado.id)
            .where(
                func.lower(Estado.nombre) == "autorizado",
                Solicitud.borrado_logico == False,
                Solicitud.id_entrega.is_(None),
                Solicitud.fecha_para_retiro == fecha,
                Solicitud.id_tipo_comida == tipo_comida,
            )
            .group_by(Sector.id, Sector.nombre)
            .order_by(func.count().desc(), Sector.nombre)
        )
        return [
            {"id": id_sector, "nombre": nombre, "pendientes": cantidad}
            for id_sector, nombre, cantidad in db.session.execute(consulta).all()
        ]

    def listar_comida_por_id_fecha(self, id, fecha):
        """
        Lista las solicitudes autorizadas y activas de una persona para una fecha.

        También excluye personal borrado lógicamente. Cada solicitud se convierte
        en un diccionario serializable e indica si ya tiene una entrega asociada.

        Args:
            id (int): Identificador del personal.
            fecha (date): Fecha exacta de retiro.

        Returns:
            list[dict]: Diccionarios con `fecha_retiro`, `id_tipo_comida`,
            `tipo_comida`, `menu`, `estado` y `ya_entregada`. Devuelve una lista
            vacía si no hay coincidencias.
        """
        solicitudes= db.session.scalars(select(Solicitud).join(Personal, Solicitud.id_personal == Personal.id).join(Estado, Solicitud.id_estado == Estado.id).where(Personal.id == id , Solicitud.fecha_para_retiro == fecha , Solicitud.borrado_logico == False,Personal.borrado_logico == False, func.lower(Estado.nombre) == "autorizado")).all()
        return [{
        "fecha_retiro": str(s.fecha_para_retiro),
        "id_tipo_comida": s.id_tipo_comida,
        "tipo_comida": s.tipo_comida.tipo,  
        "menu": s.menu.name,              
        "estado": s.estado.nombre,
        "ya_entregada": s.id_entrega is not None,
        } for s in solicitudes]
        


