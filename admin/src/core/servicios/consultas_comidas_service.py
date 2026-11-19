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
    Servicio encargado de gestionar y consultar las comidas autorizadas
    y las solicitudes asociadas al personal del hospital.
    """
    def buscar_autorizadas(self, fecha_desde, fecha_hasta, dni, nya, sector, tipo_comida, pagina:int, por_page:int, formato ):
        """
        Obtiene un listado paginado de solicitudes de comidas autorizadas según diversos filtros.

        Es buscar_solicitudes limitada al estado 'autorizado': los argumentos y el resultado
        son los mismos.
        """
        return self.buscar_solicitudes(("autorizado",), fecha_desde, fecha_hasta, dni, nya, sector,
                                       tipo_comida, pagina, por_page, formato)

    def buscar_solicitudes(self, estados, fecha_desde, fecha_hasta, dni, nya, sector, tipo_comida, pagina:int, por_page:int, formato="json"):
        """
        Obtiene un listado paginado de solicitudes de comidas, en cualquiera de sus estados.

        Permite filtrar los resultados por fecha de retiro, documento (DNI), 
        nombre o apellido de la persona, sector o tipo de comida y aplica
        paginación sobre los resultados obtenidos.

        Args:
            estados (tuple[str] | None): Nombres de los estados a incluir ('confirmado',
                'autorizado', 'rechazado'). None incluye todos.
            fecha (str | date, optional): Fecha de retiro para filtrar las solicitudes.
            dni (int , optional): Número de documento de la persona.
            nya (str, optional): Nombre o apellido para búsqueda parcial e insensible a mayúsculas.
            sector (int , optional): Identificador del sector para filtrar.
            tipo_comida (int , optional): Identificador de tipo de comida.
            pagina (int): Número de la página actual que se desea consultar.
            por_page (int): Cantidad máxima de registros por página.

        Returns:
            tuple: Una tupla que contiene:
                - resultados (list): Lista de tuplas con las solicitudes y el personal correspondiente.
                - total (int): Cantidad total de registros que coinciden con los filtros.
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
        Cuenta, por sector, las comidas autorizadas que todavía no se entregaron.

        Lo usa el kiosco del Sector Comedor para ofrecer primero los sectores con más
        comidas pendientes.

        Args:
            fecha (date): Fecha de retiro a consultar.
            tipo_comida (int): Identificador del tipo de comida.

        Returns:
            list[dict]: Una entrada {"id", "nombre", "pendientes"} por cada sector con al
            menos una comida pendiente, ordenadas de mayor a menor cantidad.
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

    def listar_comida_por_id_fecha(self,id, fecha):
        """
        Obtiene el detalle de las comidas asociadas a una persona específica en una fecha dada.

        Recupera las solicitudes activas de un personal en base a su identificador 
        y a la fecha de retiro seleccionada, devolviendo una estructura 
        serializable con los datos clave de la comida.

        Args:
            id (int): Identificador del personal 
            fecha (date | str): Fecha de retiro para las comidas.

        Returns:
            list[dict]: Lista de diccionarios con el detalle de cada comida encontrada,
            incluyendo fecha de retiro, tipo de comida, menú y estado.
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
        


