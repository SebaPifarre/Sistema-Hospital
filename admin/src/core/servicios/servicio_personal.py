"""Servicio de personal: acceso a datos de las personas del hospital.

Alta, consulta, modificación, baja y búsqueda paginada con filtros. No valida
permisos ni datos de entrada: eso lo hacen los validadores y los controladores.
Hay dos tipos de baja: la lógica (``borrado_logico``, la persona deja de existir
para el sistema) y la desactivación (``activo = False``, sigue existiendo).
"""
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.personal_hospital_related.tipos_personal_hospital import TipoPersonalHospital
from src.core.modelos.servicios_related.solicitudes import Solicitud
from sqlalchemy import select, func, or_, update, cast, String, exists
from sqlalchemy.orm import joinedload
from src.core.database import db
from src.core.utils.busqueda_texto import contiene_sin_tildes
from src.core.servicios.servicio_menu import ServicioMenu
import logging

logger = logging.getLogger(__name__)

# como se aplica cada filtro de buscar_personal: criterio -> funcion que recibe el valor y devuelve la condicion
FILTROS = {
    # texto es nombre o apellido
    "texto": lambda v: or_(contiene_sin_tildes(Personal.nombre, v), contiene_sin_tildes(Personal.apellido, v)),
    "sector_id": lambda v: Personal.sector_id == v,
    "tipo_id": lambda v: Personal.id_tipo_personal == v,
    "activo": lambda v: Personal.activo == v,
    # personal de ese sector + los residentes (que rotan y no pertenecen a un sector fijo)
    "sector_o_residentes": lambda v: or_(Personal.sector_id == v,
                                         Personal.tipo_personal.has(TipoPersonalHospital.nombre == "Residente")),
}

# columnas por las que se puede ordenar ("apellido" desempata con nombre)
ORDENES = {
    "apellido": (Personal.apellido, Personal.nombre),
    "dni": (Personal.dni,),
    "fecha": (Personal.created_at,),
}

class ServicioPersonal:
    """Operaciones sobre la tabla de personal. Los métodos se llaman sin instanciar."""

    def create_personal(registrar_log=True, **datos):
        """Crea una persona con datos ya validados.

        Si el DNI pertenece a una persona dada de baja (``borrado_logico``), se
        reutiliza su fila con los datos nuevos y queda activa, porque el DNI es único.

        Args:
            registrar_log: False en la importación masiva, que deja un solo log al final.
            datos: dni, nombre, apellido, id_tipo_personal, sector_id, menu_id.
        """
        personal_nuevo = ServicioPersonal.get_personal_by_dni(datos["dni"])
        if personal_nuevo is not None and personal_nuevo.borrado_logico:
            # el DNI es unico: si la persona estaba dada de baja se reutiliza su fila con los datos nuevos
            for campo, valor in datos.items():
                setattr(personal_nuevo, campo, valor)
            personal_nuevo.borrado_logico = False
            personal_nuevo.activo = True
        else:
            personal_nuevo = Personal(**datos)
            db.session.add(personal_nuevo)
        db.session.commit()
        if registrar_log:
            logger.info("Personal creado (id=%s, tipo=%s, sector=%s)", personal_nuevo.id, personal_nuevo.id_tipo_personal, personal_nuevo.sector_id)
        return personal_nuevo

    def listar_personal_por_sector(sector_id):
        """Devuelve el personal de un sector, sin contar a los dados de baja."""
        return db.session.scalars(select(Personal).where(Personal.sector_id == sector_id, Personal.borrado_logico == False)).all()

    def get_personal_by_id(id):
        """Devuelve la persona, o None si no existe o está dada de baja."""
        aux = db.session.get(Personal, id)
        if (aux is None or aux.borrado_logico):
            return None
        return aux

    def get_personal_by_dni(dni):
        """Devuelve la persona con ese DNI, o None.

        Incluye a las dadas de baja, porque el DNI es único en la base.
        """
        aux = db.session.scalar(select(Personal).where(Personal.dni == dni))
        if (aux is None):
            return None
        return aux

    def modify_personal(id, **datos):
        """Actualiza los datos de una persona ya validados.

        Args:
            datos: dni, nombre, apellido, id_tipo_personal, sector_id, menu_id.

        Returns:
            La persona actualizada, o None si no existe ese id.
        """
        personal_modificar = db.session.scalar(
            update(Personal).where(Personal.id == id).values(**datos).returning(Personal)
        )
        db.session.commit()
        if personal_modificar is not None:
            logger.info("Personal modificado (id=%s)", id)
        return personal_modificar    # None si no existe ese id

    def desactivar_personal(id):
        """Marca a la persona como inactiva (``activo = False``) sin borrarla.

        Returns:
            La persona, o None si no existe.
        """
        persona = db.session.get(Personal, id)
        if persona is None:
            return None
        persona.activo = False
        db.session.commit()
        logger.info("Personal desactivado (id=%s)", id)
        return persona

    def tiene_pedidos(id):
        """True si la persona tiene al menos una solicitud asociada."""
        return db.session.scalar(select(exists().where(Solicitud.id_personal == id)))

    def eliminar_personal(id):
        """Da de baja lógica a la persona (``borrado_logico = True``).

        Returns:
            La persona, o None si no existe.
        """
        persona = db.session.get(Personal, id)
        if persona is None:
            return None
        persona.borrado_logico = True
        db.session.commit()
        return persona

    def get_tipos_personal():
        """Devuelve todos los tipos de personal."""
        return db.session.scalars(select(TipoPersonalHospital)).all()

    def buscar_personal(criterios, orden="apellido", sentido="asc", pagina=1, por_pagina=25):
        """Busca personal con filtros, orden y paginación. Excluye a los dados de baja.

        Args:
            criterios: dict con dni, texto, sector_id, tipo_id, activo y
                sector_o_residentes. Un valor None no filtra por ese campo.
            orden: "apellido", "dni" o "fecha".
            sentido: "asc" o "desc".
            pagina: número de página, desde 1.
            por_pagina: cantidad de resultados por página.

        Returns:
            Una tupla (personal de la página, total de resultados antes de paginar).
            Si el DNI no es numérico o tiene más de 8 dígitos, devuelve ([], 0).
        """
        # las personas dadas de baja nunca se listan; de los criterios solo se aplican los que tienen valor
        condiciones = [Personal.borrado_logico == False]
        condiciones += [FILTROS[campo](valor) for campo, valor in criterios.items()
                        if valor is not None and campo in FILTROS]

        dni = criterios.get("dni")
        if dni is not None:
            if not (dni.isascii() and dni.isdigit() and len(dni) <= 8):
                return [], 0    # si el dni es muy largo ni pregunta en la base de datos

            # el DNI es numerico, se pasa a texto para buscar por coincidencia parcial
            condiciones.append(cast(Personal.dni, String).like(f"{dni}%"))

        columnas = list(ORDENES.get(orden, ORDENES["apellido"]))
        if sentido == "desc":
            columnas = [c.desc() for c in columnas]
        # el id desempata para que la paginacion sea estable
        query = select(Personal).where(*condiciones).order_by(*columnas, Personal.id)

        # total de resultados antes de paginar
        total_resultados = db.session.scalar(select(func.count()).select_from(query.order_by(None).subquery()))

        # el tipo y el sector se traen junto con cada fila (el listado los muestra), si no habria una consulta extra por fila
        offset = (pagina - 1) * por_pagina
        personal_paginated = db.session.scalars(
            query.options(joinedload(Personal.tipo_personal), joinedload(Personal.sector)).offset(offset).limit(por_pagina)
        ).all()

        return personal_paginated, total_resultados

    def get_menus():
        """Devuelve todos los menús."""
        return ServicioMenu.get_all_menus()