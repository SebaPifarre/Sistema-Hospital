from collections import defaultdict
from sqlalchemy import select
from src.core.database import db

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


'''class ErrorNegocio(Exception):
    codigo = 400

    def __init__(self, errores): 
        if isinstance(errores, str): # Si es un string, lo convierto a lista para poder unirlo con join.
            errores = [errores]

        super().__init__("; ".join(errores)) 
        self.errores = errores 


class Prohibido(ErrorNegocio):
    codigo = 403

class Conflicto(ErrorNegocio):
    codigo = 409
'''

class ServicioPedido: # aca el modelo se comunica con la bd

    def _es_residente(persona) -> bool:
        if persona.tipo_personal == "Residente":
            return True
        
        
    def _chequear_personal(session, solicitudes: list[dict], sector) -> dict[int, Personal]:

        '''
        Solicitudes tiene la forma: 
        solicitud = [
            {"id_personal": 1, "tipo_comida": "almuerzo"},
            {"id_personal": 1, "tipo_comida": "cena"},
            {"id_personal": 2, "tipo_comida": "cena"},
            y así...
        ]'''

        # Esto elimina repetidos, siguiendo lo de arriba, me queda {1, 2} y no {1, 1, 2}.
        ids = {s["id_personal"] for s in solicitudes} # De cada solicitud s todo el id_personal.

        personal = {}
        # En la bd se va a ejecutar (gracias a session) un select de todos los personales cuyo id esté en ids.
        # Retorna un iterable de objets Personal y lo convierto a un diccionario (p.id: p) para poder acceder a ellos por id.
        for p in session.scalars(select(Personal).where(Personal.id.in_(ids))):
            personal[p.id] = p # El id del personal es la key, y el objeto Personal es el value.


        errores = []
        for id_personal in ids: 
            p = personal.get(id_personal)
            if p is None:
                errores.append(f"El personal con id {id_personal} no existe.")
            elif not p.activo:
                errores.append(f"El personal con id {id_personal} está inactivo.")
            elif ((not ServicioPedido._es_residente(p)) and (p.sector_id != sector.id)):
                errores.append(f"El personal con id {id_personal} no pertenece al sector {sector.nombre}.")

        if errores: 
            raise ValueError(f"Errores de validación: {errores}")
        return personal
    

    def _mapear_tipos_comida(session, nombres_tipos: set[str]) -> dict[str, int]:
        # Traducir nombres de comida a  ids de la tabla.
        tipos = {}
        for t in session.scalars(select(TipoDeComida)):
            tipos[t.tipo.lower()] = t.id 
            # {"desayuno": 1, "almuerzo": 2, "merienda": 3, "cena": 4}

        return tipos
    

    def _id_por_nombre(session, modelo_dnd_buscar, columna_q_contiene_nom, valor: str) -> int:
        # Ret el id de un reg buscándolo por nombre.
        id_ = session.scalar(
            select(modelo_dnd_buscar.id).where(func.lower(columna_q_contiene_nom) == valor.lower())
        )
        if id_ is None:
            # Falta un dato precargado (es problema del sistema)
            raise RuntimeError(f"Falta en la base: {modelo.__name__}={valor!r}")
        return id_
    

    def _cupos_bloqueados(session, id_sector: int, ids_comida: list[int]) -> dict[int, int]:
        cupos = session.scalars(
            select(Cupo) # traigo las filas de cupos del sector y de los tipos de comida que me interesan.
            .where(Cupo.id_sector == id_sector, Cupo.id_tipo_comida.in_(ids_comida))
            .order_by(Cupo.id)         
            .with_for_update()         # Bloquea las filas de cupos para que nadie más pueda leerlas ni escribirlas hasta que se haga commit o rollback. 
        )
        return {c.id_tipo_comida: c.cantidad for c in cupos} # {id_tipo_comida: }


    def _regulares_usados(session, id_sector, desde, hasta, ids_comida, id_regular, id_rechazado):
        #Cuenta solicitudes regulares ya existentes por fecha, tipo de comida
        filas = session.execute(
            select(Solicitud.fecha_para_retiro, Solicitud.id_tipo_comida, func.count()) # func.count() es el COUNT(*) de sql.
            .where(
                Solicitud.id_sector == id_sector, # solo las del id de ese sector.
                Solicitud.fecha_para_retiro.between(desde, hasta),
                Solicitud.id_tipo_comida.in_(ids_comida), # solo las comidas del pedido.
                Solicitud.id_tipo_solicitud == id_regular, 
                Solicitud.id_estado != id_rechazado,     # lo rechazado no ocupa cupo
            )
            .group_by(Solicitud.fecha_para_retiro, Solicitud.id_tipo_comida) # junta las filas iguales y cuenta cuántas hay en cada grupo.
        )
        # dict final usa tupla como clave.
        return {(fecha, comida): n for fecha, comida, n in filas}

    def _rango(desde: date, hasta: date):
        # genera cada día entre desde y hasta, ambos inclusive, para poder iterar.
        for n in range((hasta - desde).days + 1):
            yield desde + timedelta(days=n) 



    def crear_pedido(session, usuario, datos: dict) -> Pedido:

        # Crea un pedido con todas sus solic. asociadas.
        # datos es lo que viene del json, ya validado por validador_pedido.py
        # El sector siempre sale del user autenticadooo

        # Check sector.
        if usuario.sector_id is None:
            raise ValueError("El usuario no tiene un sector asociado.")
        sector = session.get(Sector, usuario.sector_id)

        if not sector.activo:
            raise ValueError(f"El sector {sector.nombre} está inactivo.")
        
        solicitudes = datos["solicitudes"]
        personal = ServicioPedido._chequear_personal(session, solicitudes, sector)


        # Quiero para cada comida del pedido, su id y sus soli.
        nombres_comidas = {s["tipo_comida"] for s in solicitudes}
        por_comida = {}
        for nombre in nombres_comidas:
            id_comida = ServicioPedido._id_por_nombre(session, TipoDeComida, TipoDeComida.tipo, nombre)
            for s in solicitudes:
                if s["tipo_comida"] == nombre:
                    por_comida.append(s)

        ids_comida = list(por_comida)


        id_perioricidad = ServicioPedido._id_por_nombre(session, Periodicidad, Periodicidad.nombre, datos["periodicidad"])
        id_confirmado = ServicioPedido._id_por_nombre(session, Estado, Estado.nombre, "confirmado")
        id_rechazado = ServicioPedido._id_por_nombre(session, Estado, Estado.nombre, "rechazado")
        id_regular = ServicioPedido._id_por_nombre(session, TipoSolicitud, TipoSolicitud.nombre, "regular")
        id_excepcion = ServicioPedido._id_por_nombre(session, TipoSolicitud, TipoSolicitud.nombre, "excepcion")


        # Tema cupos.
        # Hay que ver si una solicitud es regular o excepción.
        '''
        Está cupo, y usados. restantes = cupo - usados.
        '''
        
        cupos = ServicioPedido._cupos_bloqueados(session, sector.id, ids_comida)
        usados = ServicioPedido._regulares_usados(
            session, sector.id, datos["fecha_inicio"], datos["fecha_fin"],
            ids_comida, id_regular, id_rechazado,
        )

        # Armo pedido
        pedido = Pedido(
            id_perioricidad=id_perioricidad,
            id_sector=sector.id,
            id_estado=id_confirmado,
            id_usuario=usuario.id,
            fecha_inicio=datos["fecha_inicio"],
            fecha_fin=datos["fecha_fin"],
        )

        # Crear solicitudes por cada combinación de fecha, comida y persona.
        for fecha in ServicioPedido._rango(datos["fecha_inicio"], datos["fecha_fin"]):
            for id_comida, items in por_comida.items(): # pcada comida del pedido, con la lista de solicitudes de esa comida

                # Calculas cuánto del cupo queda.
                restantes = max(cupos.get(id_comida, 0) - usados.get((fecha, id_comida), 0), 0)
                es_regular = restantes > 0

                for item in items:
                    if es_regular:
                        restantes -= 1

                    pedido.solicitudes.append(Solicitud(
                        id_sector = sector.id,
                        id_personal = item["id_personal"],
                        id_tipo_comida = id_comida,
                        id_menu = personal[item["id_personal"]].id_menu, 
                        id_estado = id_confirmado,
                        id_tipo_solicitud = id_regular if es_regular else id_excepcion,
                        fecha_para_retiro = fecha,
                    ))
        session.add(pedido)

        # Fuardado final.
        
        try:
            session.flush()                     # ejecuta los INSERT;
        except IntegrityError as exc:
            session.rollback()                  # dsp de un flush fallido
            raise ValueError(
                "Ya existe un pedido para ese sector y fecha, o una solicitud "
                "repetida para esa persona, fecha y comida."
            )


        pedido_id = pedido.id
        session.commit()                        # libera también los bloqueos de los cupos
        logger.info("Pedido %s creado por usuario %s (sector %s, %d solicitudes)",
                    pedido_id, usuario.id, sector.id, len(pedido.solicitudes))
        return pedido
       


















        """Casos de uso de pedidos: reglas de negocio y acceso a la base de datos."""
import logging
from collections import defaultdict
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from src.core.pedidos.models import (
    Estado, Pedido, Periodicidad, Solicitud, TipoDeComida, TipoSolicitud,
)
from src.core.personal.models import Personal      # ajustá las rutas
from src.core.sectores.models import Cupo, Sector

logger = logging.getLogger(__name__)

ESTADO_CONFIRMADO = "confirmado"     # estado inicial de pedido y solicitud
ESTADO_RECHAZADO = "rechazado"
TIPO_REGULAR = "regular"
TIPO_EXCEPCION = "excepcion"












def crear_pedido(session, usuario, datos: dict) -> Pedido:
    """Crea un pedido con todas sus solicitudes en una única transacción.

    `datos` es la salida de `validar_crear_pedido`. El sector sale siempre del
    usuario autenticado, nunca del cliente.
    """
    # --- 1. Sector del usuario ---
    if usuario.id_sector is None:
        raise Prohibido("El usuario no tiene un sector asociado.")
    sector = session.get(Sector, usuario.id_sector)
    if not sector.activo:
        raise ErrorNegocio("El sector está inactivo.")

    # --- 2. Reglas sobre las personas ---
    solicitudes = datos["solicitudes"]
    personal = _cargar_personal(session, solicitudes, sector)

    # --- 3. Catálogos: nombres -> ids (una consulta cada uno) ---
    tipos = _mapa_tipos_comida(session, {s["tipo_comida"] for s in solicitudes})
    por_comida = defaultdict(list)                  # {id_tipo_comida: [solicitudes]}
    for s in solicitudes:
        por_comida[tipos[s["tipo_comida"]]].append(s)
    ids_comida = list(por_comida)

    id_periodicidad = _id_por_nombre(session, Periodicidad, Periodicidad.nombre, datos["periodicidad"])
    id_confirmado = _id_por_nombre(session, Estado, Estado.nombre, ESTADO_CONFIRMADO)
    id_rechazado = _id_por_nombre(session, Estado, Estado.nombre, ESTADO_RECHAZADO)
    id_regular = _id_por_nombre(session, TipoSolicitud, TipoSolicitud.nombre, TIPO_REGULAR)
    id_excepcion = _id_por_nombre(session, TipoSolicitud, TipoSolicitud.nombre, TIPO_EXCEPCION)

    # --- 4. Cupos (con bloqueo) y uso actual ---
    cupos = _cupos_bloqueados(session, sector.id, ids_comida)
    usados = _regulares_usados(
        session, sector.id, datos["fecha_inicio"], datos["fecha_fin"],
        ids_comida, id_regular, id_rechazado,
    )

    # --- 5. Armado del pedido: fechas x comidas x personas ---
    pedido = Pedido(
        id_periodicidad=id_periodicidad,
        id_sector=sector.id,
        id_estado=id_confirmado,
        id_usuario=usuario.id,
        fecha_inicio=datos["fecha_inicio"],
        fecha_fin=datos["fecha_fin"],
    )
    for fecha in _rango(datos["fecha_inicio"], datos["fecha_fin"]):
        for id_comida, items in por_comida.items():
            restantes = max(cupos.get(id_comida, 0) - usados.get((fecha, id_comida), 0), 0)
            for item in items:
                es_regular = restantes > 0
                if es_regular:
                    restantes -= 1
                pedido.solicitudes.append(Solicitud(
                    id_sector=sector.id,
                    id_personal=item["id_personal"],
                    id_tipo_comida=id_comida,
                    id_menu=personal[item["id_personal"]].id_menu,   # copia al momento de crear
                    id_estado=id_confirmado,
                    id_tipo_solicitud=id_regular if es_regular else id_excepcion,
                    fecha_para_retiro=fecha,
                ))
    session.add(pedido)

    # --- 6. Guardado: todo o nada ---
    try:
        session.flush()                     # ejecuta los INSERT; acá saltan las UNIQUE
    except IntegrityError as exc:
        session.rollback()                  # obligatorio tras un flush fallido
        raise Conflicto(
            "Ya existe un pedido para ese sector y fecha, o una solicitud "
            "repetida para esa persona, fecha y comida."
        ) from exc

    pedido_id = pedido.id
    session.commit()                        # libera también los bloqueos de los cupos
    logger.info("Pedido %s creado por usuario %s (sector %s, %d solicitudes)",
                pedido_id, usuario.id, sector.id, len(pedido.solicitudes))
    return pedido