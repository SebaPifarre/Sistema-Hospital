from collections import defaultdict
import logging
from datetime import date, datetime, timedelta
from sqlalchemy import func, select, and_
from src.core.database import db
from src.core.servicios.comidas_asignadas import comidas_asignadas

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
from src.core.servicios.comidas_asignadas import comidas_asignadas
from src.core.servicios.service_configuraciones import ConfiguracionesService

from src.core.servicios.servicio_permisos_operacion import ServicioPermisosOperacion
from src.core.utils.hora_local import hoy_local


def _a_fecha(valor) -> date:
    """Normaliza a date un valor que la base devuelve como datetime (fecha_para_retiro es DateTime)."""
    return valor.date() if isinstance(valor, datetime) else valor


class ServicioPedido:
    """
    Gestiona las operaciones relacionadas con los pedidos de comidas.

    Permite crear, consultar, modificar y eliminar pedidos realizados
    por los Jefes de Servicio, aplicando las reglas de negocio y las
    restricciones correspondientes a cada sector.

    Gestiona las solicitudes nominadas asociadas a los pedidos,
    considerando los tipos de comida, menús, cupos y estados.
    """

    # En cuanto a la session:
    # Los métodos públicos del servicio obtienen la sesión mediante db.session, 
    # mientras que los métodos auxiliares reciben esa sesión como parámetro.

    def _es_residente(self, persona: Personal) -> bool:
        """Verifica si una persona pertenece al tipo de personal Residente."""

        if persona.tipo_personal.nombre.casefold() == "residente":
            return True
        return False
        
        
    def _chequear_personal(self, session, solicitudes: list[dict], sector) -> dict[int, Personal]:
        """Valida que el personal solicitado exista, esté activo y pueda incorporarse al pedido del sector."""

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

            elif ((not self._es_residente(p)) and (p.sector_id != sector.id)):
                errores.append(f"El personal con id {id_personal} no pertenece al sector {sector.nombre}.")

        if errores: 
            raise ValueError(f"Errores de validación: {errores}")
        return personal
    

    def _chequear_comidas_de_residentes(self, session, personas: dict[int, Personal], por_comida: dict,
                                        mapa_comidas: dict[str, int], inicio: date, fin: date,
                                        sector, id_rechazado: int, fechas_excluidas=None) -> None:
        """
        Valida que los residentes del pedido no tengan ya esa comida en otro sector.

        Un residente puede recibir comida de cualquier sector, pero como máximo
        una de cada tipo por día. Cuenta lo de otros sectores (por ejemplo, el
        almuerzo generado en Residentes), incluidas las rechazadas; dentro del
        mismo sector ya no puede haber pedidos superpuestos. El índice único de
        solicitudes lo garantiza igual; esto es para responder con un mensaje claro.
        """

        # (id_personal, id_comida) pedidos para residentes.
        pedidas = {
            (item["id_personal"], id_comida)
            for id_comida, items in por_comida.items()
            for item in items
            if self._es_residente(personas[item["id_personal"]])
        }
        if not pedidas:
            return

        ids_residentes = sorted({id_personal for id_personal, _ in pedidas})

        filas = comidas_asignadas(
            session, ids_residentes, inicio, fin,
            sorted({id_comida for _, id_comida in pedidas}),
            id_rechazado, sector_id_excluir=sector.id,
        )

        nombres_comidas = {id_comida: nombre for nombre, id_comida in mapa_comidas.items()}

        errores = []
        for id_personal, fecha, id_comida, otro_sector, rechazada in sorted(filas, key=lambda f: (f[1], f[0], f[2])):

            if fechas_excluidas and _a_fecha(fecha) in fechas_excluidas:
                continue

            if (id_personal, id_comida) not in pedidas:
                continue

            persona = personas[id_personal]
            estado = " rechazado" if rechazada else ""
            errores.append(
                f"El residente {persona.nombre} {persona.apellido} ya tiene {nombres_comidas[id_comida]}{estado} "
                f"el {fecha:%d/%m/%Y} en el sector {otro_sector.nombre}."
            )

        if errores:
            raise ValueError(f"Errores de validación: {errores}")


    def _mapear_tipos_comida(self, session, nombres_tipos: set[str]) -> dict[str, int]:
        """Obtiene un diccionario que relaciona los nombres de los tipos de comida con sus IDs."""

        tipos = {}
        for t in session.scalars(select(TipoDeComida)):
            tipos[t.tipo.lower()] = t.id 
            # {"desayuno": 1, "almuerzo": 2, "merienda": 3, "cena": 4}

        return tipos
    

    def _id_por_nombre(self, session, modelo_dnd_buscar, columna_q_contiene_nom, valor: str) -> int:
        """Busca y devuelve el ID de un registro a partir de su nombre."""

        identificador = session.scalar(
            select(modelo_dnd_buscar.id).where(
                func.lower(columna_q_contiene_nom) == valor.lower())
        )
        if identificador is None:
            # Falta un dato precargado (es problema del sistema)
            raise RuntimeError(f"Falta en la base: {modelo_dnd_buscar.__name__}={valor!r}")
        return identificador


    def _bloquear_sector(self, session, sector_id: int) -> None:
        """Bloquea el registro del sector durante la transacción para evitar operaciones concurrentes."""

        session.execute(
            select(Sector.id)
            .where(Sector.id == sector_id)
            .with_for_update()
        ).all()
    

    def _cupos_bloqueados(self, session, id_sector: int, ids_comida: list[int]) -> dict[int, int]:
        """Busca los cupos de un sector para determinados tipos de comida, los bloquea temporalmente y devuelve sus cantidades. """

        # Busca en la BD los cupos del sector indicado y de los tipos de comida que aparecen en ids_comida.

        cupos = session.scalars(
            select(Cupo) # Traigo las filas de cupos del sector y de los tipos de comida que me interesan.
            .where(Cupo.id_sector == id_sector, Cupo.id_tipo_comida.in_(ids_comida))
            .order_by(Cupo.id)         
            .with_for_update()         # Bloquea las filas de cupos para que nadie más pueda leerlas ni escribirlas hasta que se haga commit o rollback. 
        ).all()

        # Se construye un diccionario con el id de cada tipo de comida y su cupo.

        # La clave es el id del tipo de comida, el valor es el cupo asignado.
        resultado = {c.id_tipo_comida: c.cantidad_de_comensales for c in cupos}
        if set(ids_comida) - resultado.keys(): # 
            raise ValueError("No hay cupo configurado para una o más comidas del sector.")


        if any(cantidad < 0 for cantidad in resultado.values()):
            raise RuntimeError("Hay cupos negativos configurados en la base de datos.")
        
        return resultado 
    

    def _regulares_usados(self, session, id_sector, desde, hasta, ids_comida, id_regular, id_rechazado, pedido_id_excluir=None):
        """ Cuenta cuántas solicitudes regulares ya existen en un sector, para cada fecha y tipo de comida."""

        consulta = (
            select(
                Solicitud.fecha_para_retiro,
                Solicitud.id_tipo_comida,
                func.count()
            )
            .join(Pedido, Solicitud.id_pedido == Pedido.id) # Para que no haya drama con Pedido y solicitud.
            .where(
                Solicitud.id_sector == id_sector, # Busca en la BD las solicitudes que pertenecen al sector indicado.
                Solicitud.fecha_para_retiro.between(desde, hasta), # Filtra por fechas: solo considera las solicitudes entre desde y hasta.
                Solicitud.id_tipo_comida.in_(ids_comida), # solo las comidas del pedido.
                Solicitud.id_tipo_solicitud == id_regular, 
                Solicitud.id_estado != id_rechazado,     # lo rechazado no ocupa cupo
                Pedido.borrado_logico.is_(False),
            )
        )
        
        # Para calcular cuánto cupo ocupan otros pedidos, sin contar las solicitudes del pedido actual.
        if pedido_id_excluir is not None: 
            consulta = consulta.where(
                Pedido.id != pedido_id_excluir
            )

        consulta = consulta.group_by(
            Solicitud.fecha_para_retiro,
            Solicitud.id_tipo_comida
        )

        # dict final usa tupla como clave. Y su valor es la cantidad de solicitudes regulares existentes.
        filas = session.execute(consulta)

        return {
            (_a_fecha(fecha), comida): cantidad
            for fecha, comida, cantidad in filas
        }
        


    def _rango(self, desde: date, hasta: date):
        """Genera las fechas comprendidas entre dos fechas, incluyendo ambos extremos."""

        for n in range((hasta - desde).days + 1):
            yield desde + timedelta(days=n) # yield -> como un return que guarda contexto. 
                                            # timedelta -> representa una duración o un intervalo de tiempo.


    def _existe_pedido_en_rango(self, session, sector_id, inicio, fin, pedido_id_excluir=None) -> bool:
        """Verifica si existe un pedido activo del sector cuyo período se superponga con el indicado."""

        consulta = select(Pedido.id).where(
            Pedido.id_sector == sector_id,

                # Los rangos de fechas se superponen.
                Pedido.fecha_inicio <= fin,
                Pedido.fecha_fin >= inicio,

                # Solo considero los pedidos no eliminados.
                Pedido.borrado_logico.is_(False)
        )

        # Si estoy modificando un pedido, quiero buscar pedidos superpuestos, pero sin contar el pedido que estoy modificando.
        if pedido_id_excluir is not None:
            consulta = consulta.where(Pedido.id != pedido_id_excluir)

        
        pedido_id = session.scalar(consulta.limit(1))

        return pedido_id is not None


    def _obtener_pedidos_en_rango(self, session, sector_id, inicio, fin, pedido_id_excluir=None) -> list[dict]:
        """
        Obtiene los pedidos activos de un sector cuyas fechas
        se superponen con el período indicado.

        Devuelve una lista con las fechas ocupadas y los IDs
        de los pedidos correspondientes.
        """

        consulta = select(Pedido).where(
            Pedido.id_sector == sector_id,

            # Los rangos de fechas se superponen
            Pedido.fecha_inicio <= fin,
            Pedido.fecha_fin >= inicio,

            # Solo considero los pedidos no eliminados.
            Pedido.borrado_logico.is_(False)
        )

        if pedido_id_excluir is not None:
            consulta = consulta.where(Pedido.id != pedido_id_excluir)

        pedidos = session.scalars(consulta).all() # QUiero que me devuelva TODOS los objetos Pedido encontrados.

        conflictos = []

        for pedido in pedidos:
            for fecha in self._rango(
                max(inicio, _a_fecha(pedido.fecha_inicio)),
                min(fin, _a_fecha(pedido.fecha_fin))
            ):
                conflictos.append({
                    "fecha": fecha.isoformat(),
                    "request_id": pedido.id
                })

        return conflictos


    def _validar_residentes_entre_sectores(self, session, solicitudes, personas, mapa_comidas, sector_id, inicio, fin, fechas_excluidas=None):
        """
        Verifica que los residentes no tengan asignada la misma comida
        en la misma fecha en otro sector.

        Si encuentra conflictos, devuelve HTTP 409 indicando
        persona, fecha, comida y sector.
        """

        # Me quedo solamente con las solicitudes de residentes.
        solicitudes_residentes = [
            s for s in solicitudes
            if self._es_residente(personas[s["id_personal"]])
        ]

        if not solicitudes_residentes:
            return

        # Me agarro los ids de residentes y los ids de sus comidas.
        ids_residentes = sorted({
            s["id_personal"] for s in solicitudes_residentes
        })

        ids_comidas = {
            mapa_comidas[s["tipo_comida"].casefold()]
            for s in solicitudes_residentes
        }

        # Busco solicitudes existentes en otros sectores.
        consulta = (
            select(Solicitud, Sector.nombre, TipoDeComida.tipo) # Lo que quiero.
            .join(Pedido, Solicitud.id_pedido == Pedido.id) # Relaciones ...
            .join(Sector, Solicitud.id_sector == Sector.id)
            .join(TipoDeComida, Solicitud.id_tipo_comida == TipoDeComida.id)
            .where(
                Solicitud.id_personal.in_(ids_residentes), # filtro x residentes involucrados.
                Solicitud.id_tipo_comida.in_(ids_comidas),
                Solicitud.id_sector != sector_id, # excluyo el sector que está llamando.
                func.date(Solicitud.fecha_para_retiro).between(inicio, fin),
                Solicitud.borrado_logico.is_(False),
                Pedido.borrado_logico.is_(False)
            )
        )

        existentes = session.execute(consulta).all()

        # Ignoro solicitudes de fechas que no vamos a cargar.
        if fechas_excluidas:
            existentes = [
                fila
                for fila in existentes
                if _a_fecha(fila[0].fecha_para_retiro) not in fechas_excluidas
            ]

        # Armo las combinaciones que se quieren solicitar.
        # Me va a quedar algo con id_personal, tipo_de_comida.
        combinaciones_nuevas = {
            (
                s["id_personal"],
                mapa_comidas[s["tipo_comida"].casefold()]
            )
            for s in solicitudes_residentes
        }

        conflictos = []

        # Compruebo si alguna solicitud existente coincide.
        for solicitud, nombre_sector, nombre_comida in existentes:

            # Armamos la clave (personal con tipo de comida) (partiendo de existentes)
            clave = (
                solicitud.id_personal,
                solicitud.id_tipo_comida
            )

            # Si estamos intentando agregar una clave que YA existe.
            if clave in combinaciones_nuevas:
                conflictos.append({
                    "persona": solicitud.id_personal,
                    "fecha": _a_fecha(
                        solicitud.fecha_para_retiro
                    ).isoformat(),
                    "comida": nombre_comida,
                    "sector": nombre_sector
                })

        # Si hay conflictos, rechazo toda la operación.
        if conflictos:
            raise Conflict(
                f"Los residentes ya tienen comidas asignadas "
                f"en otros sectores: {conflictos}"
            )




    def crear_pedido(self, usuario_id: int, sector_id: int, datos: dict, permiso_token: str = "") -> Pedido:
        """
            Crea un pedido de comidas para el sector indicado.

            Valida las fechas, el personal y los cupos disponibles.
            Genera las solicitudes nominadas para cada fecha y tipo de comida,
            clasificándolas como Regulares o Excepciones según el cupo.

            Args:
                usuario_id (int): ID del usuario que realiza el pedido.
                sector_id (int): ID del sector al que pertenece el pedido.
                datos (dict): Información validada del pedido, incluyendo fechas,
                    periodicidad y solicitudes de comidas.
                permiso_token (str): Token temporal que acredita que el usuario
                        inició la operación dentro del horario permitido.
    

            Returns:
                Pedido: Pedido creado con sus solicitudes asociadas.

            Raises:
                ValueError: Si los datos del pedido o del personal son inválidos.
                Forbidden: Si el usuario no tiene permisos para operar en el sector.
                Conflict: Si existe un pedido activo para el mismo período.
                IntegrityError: Si se produce un error de integridad en la base de datos.
        """


        # datos es lo que viene del json, ya validado por validador_pedido.py
        # El sector siempre sale del user autenticadooo

        session = db.session # Para tenerlo más a mano.
        try:
            usuario = session.get(Usuario, usuario_id)
            if usuario is None:
                raise ValueError("El usuario no existe.")
            
            sector = session.get(Sector, sector_id)
            if sector is None: 
                raise ValueError("El sector no existe")
            
            # Chequeo extra, además del decorator.
            if not self.puede_operar(usuario_id, sector_id):
                raise Forbidden(
                    "No tenés permisos para crear pedidos en ese sector."
                )
            
            inicio = datos["fecha_inicio"]
            fin = datos["fecha_fin"]
            solicitudes = datos["solicitudes"]
            fechas_excluidas = datos.get("fechas_excluidas", set())

            if not isinstance(inicio, date) or not isinstance(fin, date) or fin < inicio or inicio < hoy_local():
                raise ValueError("Fechas inválidas")


            # Valido el horario de corte.
            configuraciones = ConfiguracionesService()

            # Valido que la operación se haya iniciado dentro del horario y que su autorización temporal siga vigente.
            permiso = ServicioPermisosOperacion().validar_permiso(permiso_token, usuario_id, 'crear', fecha_inicio=inicio, fecha_fin=fin)

            
            if not solicitudes:
                raise ValueError("Se requere al menos una solicitud")


            # Bloqueo sector.
            self._bloquear_sector(session, sector_id)

            conflictos_fechas = self._obtener_pedidos_en_rango(session, sector_id, inicio, fin)

            conflictos_fechas = [
                conflicto
                for conflicto in conflictos_fechas
                if date.fromisoformat(conflicto["fecha"]) not in fechas_excluidas
            ]

            
            if conflictos_fechas:
                fechas = ", ".join(
                    date.fromisoformat(conflicto["fecha"]).strftime("%d/%m/%Y")
                    for conflicto in conflictos_fechas
                )

                error = Conflict(
                    f"Ya existen pedidos para las siguientes fechas: {fechas}."
                )
                # Conservamos los IDs para que el portal ofrezca editar el pedido existente.
                error.conflictos = conflictos_fechas
                raise error
            
            personas = self._chequear_personal(session, solicitudes, sector)

            
            # Quiero para cada comida del pedido, su id y sus soli.
            nombres_comidas = {soli["tipo_comida"].casefold()
                                for soli in solicitudes}
            
            mapa_comidas = self._mapear_tipos_comida(session, nombres_comidas)


            # Chequeo de residentes.
            self._validar_residentes_entre_sectores(session, solicitudes, personas, mapa_comidas, sector_id, inicio, fin, fechas_excluidas=fechas_excluidas)

            # Hay que agrupar las solicitudes según su tipo de comida.
            por_comida = defaultdict(list) # Al acceder a una clave que no existe, crea automáticamente una lista vacía para esa clave.

            for soli in solicitudes:
                # Obtener nombre de la comida.
                nom_comida = soli["tipo_comida"].lower()

                # Buscar su id en el mapa.
                id_comida = mapa_comidas[nom_comida]

                # Agrego la soli a la lista correspondiente.
                por_comida[id_comida].append(soli)  # Como uso append() -> se agregan las solis al final de la listaaaaaa


            # Obtengo los ids necesarios: 

            ids_comidas = sorted(por_comida.keys()) # Obtener lista ordenada de los ids de las comidas que aparecen en el pedido.

            id_periodicidad = self._id_por_nombre(session, Periodicidad, Periodicidad.nombre, datos["periodicidad"])
            id_confirmado = self._id_por_nombre(session, Estado, Estado.nombre, "confirmado")
            id_rechazado = self._id_por_nombre(session, Estado, Estado.nombre, "rechazado")
            id_regular = self._id_por_nombre(session, TipoSolicitud, TipoSolicitud.nombre, "regular")
            id_excepcion = self._id_por_nombre(session, TipoSolicitud, TipoSolicitud.nombre, "excepcion")

            self._chequear_comidas_de_residentes(
                session, personas, por_comida, mapa_comidas, inicio, fin, sector, id_rechazado
            )


            # Consulto cupos. 
            cupos = self._cupos_bloqueados(session, sector.id, ids_comidas)
            usados = self._regulares_usados(
                session, sector.id, inicio, fin,
                ids_comidas, id_regular, id_rechazado
            )

            pedidos_creados = []        

            # Crear pedidos por cada fecha.

            for fecha in self._rango(inicio, fin):

                if fecha in fechas_excluidas:
                    continue

                # Armo pedido
                pedido = Pedido(
                    id_periodicidad = id_periodicidad,
                    id_sector = sector.id,
                    id_estado = id_confirmado,
                    fecha_inicio = fecha,
                    fecha_fin = fecha,
                    borrado_logico = False
                )
    
                combinaciones = set() 

                # El orden comienza en 1 para cada pedido.
                orden = 1
    
                # Creo las solicitudes del día.

                for id_comida, items in por_comida.items(): # p/cada comida del pedido, con la lista de solicitudes de esa comida

                    # Calcular cuánto del cupo queda.
                    restantes = max(cupos.get(id_comida, 0) - usados.get((fecha, id_comida), 0), 0)

                    for item in items:

                        persona_id = item["id_personal"]

                        clave = (persona_id, id_comida)
                        if clave in combinaciones:
                            raise ValueError(f"Solicitud repetida: {clave}")
                        
                        combinaciones.add(clave)

                        es_regular = restantes > 0 # Lo recalculo por persona.

                        if es_regular:
                            restantes -= 1

                        pedido.solicitudes.append(
                            Solicitud(
                                id_sector = sector.id,
                                id_personal = persona_id,
                                id_tipo_comida = id_comida,
                                id_menu = personas[persona_id].menu_id, 
                                id_estado = id_confirmado,
                                id_tipo_solicitud = id_regular if es_regular else id_excepcion,
                                fecha_para_retiro = fecha,
                                orden = orden
                            )
                        )
                        orden += 1

                session.add(pedido) # Guardo el pedido del día
                pedidos_creados.append(pedido)


            session.flush() # Envía las operaciones pendientes a la base de datos sin confirmar definitivamente la transacción

            # Esta acá pq la creación de pedidos y el consumo del permiso sea pt de la misma transacción
            ServicioPermisosOperacion().consumir_permiso(permiso)

            session.commit() # Confirma los cambios.

            current_app.logger.info(
                "Pedidos %s creados por el usuario %s para el sector %s",
                [pedido.id for pedido in pedidos_creados],
                usuario_id,
                sector_id
            )

            return pedidos_creados
        
        except IntegrityError:
            session.rollback()

            current_app.logger.exception(
                "Error de integridad en la base de datos. Usuario: %s, sector: %s",
                usuario_id,
                sector_id
            )

            raise 

        except Exception:
            session.rollback()
            raise


    def puede_operar(self, id_user: int, id_sector: int) -> bool:
        """
            Verifica si un usuario tiene permisos para operar en un sector.

            El usuario debe tener el rol Jefe de Servicio y estar
            asociado al sector indicado.

            Args:
                id_user (int): ID del usuario que se desea verificar.
                id_sector (int): ID del sector sobre el que desea operar.

            Returns:
                bool: True si el usuario puede operar en el sector,
                    False en caso contrario.

            Raises:
                ValueError: Si el usuario no existe.
        """

        user = db.session.get(Usuario, id_user)
        if user is None:
            raise ValueError(f"Usuario con id {id_user} no encontrado.")
        
        if user.tipo_usuario.rol.casefold() != "jefe de servicio":
            return False
        
        if user.sector_id != id_sector:
            return False
        
        return True


    def modificar_pedido(self, pedido: Pedido , usuario_id: int , sector_id: int, datos: dict, permiso_token: str = "") -> Pedido:
        """
            Modifica un pedido de comidas existente.

            Verifica que el pedido pertenezca al sector correspondiente y que
            se encuentre en estado confirmado, ya que los pedidos autorizados
            o rechazados no pueden modificarse.

            Actualiza la periodicidad y las fechas del pedido, compara las
            solicitudes originales con las recibidas y determina cuáles deben
            conservarse, eliminarse o agregarse.

            Recalcula la condición Regular o Excepción de las solicitudes según
            los cupos actuales del sector para cada fecha y tipo de comida.

            Args:
                pedido (Pedido): Pedido que se desea modificar.
                usuario_id (int): ID del usuario que realiza la modificación.
                sector_id (int): ID del sector al que pertenece el pedido.
                datos (dict): Información validada del pedido, incluyendo
                    periodicidad, fechas y solicitudes de comidas.
                permiso_token (str): Token temporal que acredita que el usuario
                    inició la operación dentro del horario permitido.

            Returns:
                Pedido: Pedido actualizado con sus solicitudes modificadas.

            Raises:
                ValueError: Si los datos ingresados o el personal son inválidos.
                IntegrityError: Si se produce un error de integridad en la
                    base de datos.
        """

        # datos es lo que viene del json, ya validado por validador_pedido.py

        session = db.session # Para tenerlo más a mano.

        try:
            usuario = session.get(Usuario, usuario_id)
            if usuario is None:
                raise ValueError("El usuario no existe.")
            
            sector = session.get(Sector, sector_id)
            if sector is None: 
                raise ValueError("El sector no existe")
            
            # Chequeo extra, además del decorator.
            if not self.puede_operar(usuario_id, sector_id):
                raise Forbidden(
                    "No tenés permisos para crear pedidos en ese sector."
                )
            
            # Obtengo los datos recibidos.
            inicio = datos["fecha_inicio"]
            fin = datos["fecha_fin"]
            solicitudes = datos["solicitudes"]

            # Los chequeo.
            if not isinstance(inicio, date) or not isinstance(fin, date) or fin < inicio or inicio < hoy_local():
                raise ValueError("Fechas inválidas")

            if not solicitudes:
                raise ValueError("Se requiere al menos una solicitud")
            
            self._bloquear_sector(session, sector_id)

            
            # Obtengo el pedido y lo chequeo.
            pedido = session.scalar(
                select(Pedido)
                .where(Pedido.id == pedido.id). with_for_update()
            )
            
            if pedido is None or pedido.borrado_logico:
                raise NotFound("El pedido no existe.")

            if pedido.id_sector != sector_id:
                raise Forbidden("El pedido no pertenece a tu sector.")
            
            # Chequeo que el estado del pedido siga siendo confirmado.
            estado_pedido = self._obtener_estado(pedido.id_estado)
            if estado_pedido is None:
                raise ValueError("El pedido tiene un estado inválido.")
            
            if estado_pedido.nombre.lower() != 'confirmado':
                raise Conflict("Solo se pueden modificar pedidos en estado 'confirmado', que no hayan sido autorizados o rechazados.")


            # Compruebo que la operación de modificación fue iniciada dentro del plazo permitido y que el permiso sigue vigente.
            permiso = ServicioPermisosOperacion().validar_permiso(
                permiso_token,
                usuario_id,
                "modificar",
                pedido_id=pedido.id
            )



            # Etapa 2: Valido fecha única.
            if inicio != fin: 
                raise ValueError("Un pedido solo puede corresponder a una fecha.")

            # Etapa 2: Ahora tmp se puede cambiar la fecha del pedido.
            if inicio != _a_fecha(pedido.fecha_inicio) or fin != _a_fecha(pedido.fecha_fin):
                raise ValueError("No se puede modificar la fecha de un pedido existente.")



            # Valido personal + chequeo que no haya más pedidos en las fechas nuevas.
            personas = self._chequear_personal(session, solicitudes, sector)
            
            if self._existe_pedido_en_rango(session, sector_id, inicio, fin, pedido_id_excluir = pedido.id):
                raise Conflict("Ya existe un pedido activo para ese sector en esas fechas.")
            

            # Obtengo ids necesarios: 
            id_periodicidad = self._id_por_nombre(session, Periodicidad, Periodicidad.nombre, datos["periodicidad"])
            id_confirmado = self._id_por_nombre(session, Estado, Estado.nombre, "confirmado")
            id_rechazado = self._id_por_nombre(session, Estado, Estado.nombre, "rechazado")
            id_regular = self._id_por_nombre(session, TipoSolicitud, TipoSolicitud.nombre, "regular")
            id_excepcion = self._id_por_nombre(session, TipoSolicitud, TipoSolicitud.nombre, "excepcion")


        
            # Quiero para cada comida del pedido, su id y sus soli.
            nombres_comidas = {soli["tipo_comida"].casefold()
                                for soli in solicitudes}
            
            mapa_comidas = self._mapear_tipos_comida(session, nombres_comidas)

            # Hay que agrupar las solicitudes según su tipo de comida.
            por_comida = defaultdict(list) # Al acceder a una clave que no existe, crea automáticamente una lista vacía para esa clave.

            for soli in solicitudes:
                # Obtener nombre de la comida.
                nom_comida = soli["tipo_comida"].lower()

                if nom_comida not in mapa_comidas:
                    raise ValueError(f"Tipo de comida inválido: {nom_comida}")

                # Buscar su id en el mapa.
                id_comida = mapa_comidas[nom_comida]

                # Agrego la soli a la lista correspondiente.
                por_comida[id_comida].append(soli)

            ids_comidas = sorted(por_comida.keys()) # Obtener lista ordenada de los ids de las comidas que aparecen en el pedido.

            self._chequear_comidas_de_residentes(
                session, personas, por_comida, mapa_comidas, inicio, fin, sector, id_rechazado
            )

            # Obtengo los cupos actuales.          
            cupos = self._cupos_bloqueados(session, sector.id, ids_comidas)

            # Obtego los cupos usados x OTROS pedidos
            usados = self._regulares_usados(
                session, sector.id, inicio, fin,
                ids_comidas, id_regular, id_rechazado, pedido_id_excluir = pedido.id
            )

            # Obtengo las solis originales.
            originales = {
                (
                    _a_fecha(soli.fecha_para_retiro),
                    soli.id_personal,
                    soli.id_tipo_comida
                ): soli
                for soli in pedido.solicitudes
                if not soli.borrado_logico
            }

            # Creo las nuevas:
            nuevas = set()

            for fecha in self._rango(inicio, fin): # Etapa 2: Ahora esto se va a ejecutar solo una vez. 
                for id_comida, items in por_comida.items(): # pcada comida del pedido, con la lista de solicitudes de esa comida
                    for item in items:
                        clave = (fecha, item["id_personal"], id_comida)

                        if clave in nuevas:
                            raise ValueError(f"Solicitud repetida: {clave}")
                        
                        nuevas.add(clave)


            claves_originales = set(originales.keys())

            a_eliminar = claves_originales - nuevas
            a_agregar = nuevas - claves_originales
            a_conservar = claves_originales & nuevas


            # Una vez que sé cuáles voy a agregar -> tengo que validar que no se estén superponiendo comidas de los mismos residentes con otros sectores.
            # Esto es para convertir esas solis nuevas al formato que espera la función auxiliar que chequea eso.

            
            # Convierto los ids de comida a sus nombres.
            nombres_por_id = {
                id_comida: nombre
                for nombre, id_comida in mapa_comidas.items()
            }


            solicitudes_a_agregar = [
                {
                    "id_personal": id_personal,
                    "tipo_comida": nombres_por_id[id_comida]
                }
                for fecha, id_personal, id_comida in a_agregar
            ]

            self._validar_residentes_entre_sectores(session, solicitudes_a_agregar, personas, mapa_comidas, sector_id, inicio, fin)

            # Tengo que saber el mayor orden que se usó en cada fecha.
            orden_por_fecha_comida = defaultdict(int) 

            for soli in pedido.solicitudes: 
                fecha = _a_fecha(soli.fecha_para_retiro)

                orden_por_fecha_comida[fecha] = max(orden_por_fecha_comida[fecha], soli.orden)

            # Elimino las solicitudes que ya no van.
            for clave in a_eliminar:
                originales[clave].borrado_logico = True

            # Creo las solicitudes que se agregaron.
            agregadas = {}

            # Me queda bastante parecido a una parte del crear_pedido, pero ahora no es un pedido nuevo, sino que estoy agregando solis a un pedido existente.
            for fecha in self._rango(inicio, fin):
                for id_comida, items, in por_comida.items():
                    for item in items:
                        id_personal = item["id_personal"]
                        clave = (fecha, id_personal, id_comida)

                        if clave not in a_agregar:
                            continue

                        orden_por_fecha_comida[fecha] += 1

                        solicitud = Solicitud (
                            id_sector=sector_id,
                            id_personal=id_personal,
                            id_tipo_comida=id_comida,
                            id_menu=personas[id_personal].menu_id,
                            id_estado=id_confirmado,
                            id_tipo_solicitud=id_excepcion,
                            fecha_para_retiro=fecha,
                            pedido=pedido, 
                            orden=orden_por_fecha_comida[fecha]
                        )



                        session.add(solicitud)

                        agregadas[(fecha, id_personal, id_comida)] = solicitud


            # Actualizo los datos grales del pedido.
            pedido.id_periodicidad = id_periodicidad

            # Solicitudes finales: 
            finales = defaultdict(list)


            # Reorganizo solicitudes finales.

            # Primero acomodo las que no cambian (las súper originales)
            for clave in a_conservar:
                fecha, _, id_comida = clave
                finales[(fecha, id_comida)].append(originales[clave])

            # Dsp las nuevas: 
            for clave in a_agregar:
                fecha, _, id_comida = clave
                finales[(fecha, id_comida)].append(agregadas[clave])

            # Recalculo lo de solicitudes regulares/excepcionales.
            for (fecha, id_comida), solicitudes_comida in finales.items():
                solicitudes_comida.sort(key=lambda s: s.orden) # Ordeno por orden de retiro.

                restantes = max(cupos[id_comida] - usados.get((fecha, id_comida), 0), 0)

                for soli_com in solicitudes_comida:
                    if restantes > 0:
                        soli_com.id_tipo_solicitud = id_regular
                        restantes -= 1

                    else: 
                        soli_com.id_tipo_solicitud = id_excepcion


            session.flush() # Ejecuta los INSERT;

            ServicioPermisosOperacion().consumir_permiso(permiso)


            session.commit() # Confirma los cambios.

            current_app.logger.info(
                "Pedido %s modificado por el usuario %s",
                pedido.id,
                usuario_id
            )
            
            return pedido
        
        except IntegrityError:
            session.rollback()

            current_app.logger.exception(
                "Error de integridad en la base de datos. Usuario: %s, sector: %s",
                usuario_id,
                sector_id
            )

            raise

        except Exception:
            session.rollback()
            raise


    def obtener_pedidos_paginados(self, page: int, sort_by: str, order: str, sector_id: int,
        fecha_desde: date | None = None, 
        fecha_hasta: date | None = None, 
        tipo_comida: int | None = None, 
        tipo_menu: int | None = None,
        estado: str | None = None):
        """
            Obtiene un listado paginado de los pedidos de un sector.

            Permite filtrar por rango de fechas, tipo de comida,
            tipo de menú y estado, además de ordenar los resultados.

            Args:
                page (int): Número de página solicitada.
                sort_by (str): Campo por el cual ordenar los pedidos.
                order (str): Sentido del ordenamiento ('asc' o 'desc').
                sector_id (int): ID del sector cuyos pedidos se consultan.
                fecha_desde (date | None): Fecha inicial del rango.
                fecha_hasta (date | None): Fecha final del rango.
                tipo_comida (int | None): ID del tipo de comida.
                tipo_menu (int | None): ID del tipo de menú.
                estado (str | None): Nombre del estado.


            Returns:
                Paginador: Pedidos de la página y datos de paginación.

            Raises:
                ValueError: Si los parámetros de paginación u ordenamiento son inválidos.
                Exception: Si ocurre un error inesperado al consultar los pedidos.
        """

        try:
            per_page = 25

            # Validar que el número de página sea válido.
            if type(page) is not int or page < 1:
                raise ValueError("El número de página debe ser mayor o igual a 1.")


            # Validar rango de fechas.
            if fecha_desde is not None and not isinstance(fecha_desde, date):
                raise ValueError("Fecha desde inválida.")

            if fecha_hasta is not None and not isinstance(fecha_hasta, date):
                raise ValueError("Fecha hasta inválida.")

            if (
                fecha_desde is not None
                and fecha_hasta is not None
                and fecha_desde > fecha_hasta
            ):
                raise ValueError(
                    "La fecha desde no puede ser posterior a la fecha hasta."
                )

            # Validar IDs recibidos.
            if tipo_comida is not None:
                if type(tipo_comida) is not int or tipo_comida <= 0:
                    raise ValueError("Tipo de comida inválido.")

            if tipo_menu is not None:
                if type(tipo_menu) is not int or tipo_menu <= 0:
                    raise ValueError("Tipo de menú inválido.")


            # Agarro solo los pedidos del sector.
            query = db.session.query(Pedido).filter(
                Pedido.id_sector == sector_id,
                Pedido.borrado_logico.is_(False)
            )


            # Filtros por fecha
            if fecha_desde is not None:
                query = query.filter(
                    Pedido.fecha_inicio >= datetime.combine(
                        fecha_desde,
                        datetime.min.time()
                    )
                )

            if fecha_hasta is not None:
                query = query.filter(
                    Pedido.fecha_inicio < datetime.combine(
                        fecha_hasta + timedelta(days=1),
                        datetime.min.time()
                    )
                )


            # Filtros por comida y menú
            condiciones_solicitud = [
                Solicitud.borrado_logico.is_(False)
            ]

            if tipo_comida is not None:
                condiciones_solicitud.append(
                    Solicitud.id_tipo_comida == tipo_comida
                )

            if tipo_menu is not None:
                condiciones_solicitud.append(
                    Solicitud.id_menu == tipo_menu
                )

            # Filtramos por solicitudes solo cuando el usuario
            # seleccionó al menos uno de estos dos criterios.
            if tipo_comida is not None or tipo_menu is not None:
                query = query.filter(
                    Pedido.solicitudes.any(
                        and_(*condiciones_solicitud)
                    )
                )

            # Filtros por estado

            # Necesitamos unir Estado si filtramos u ordenamos
            # utilizando el nombre del estado.
            if estado is not None or sort_by == "estado":
                query = query.join(
                    Estado,
                    Pedido.id_estado == Estado.id
                )

            if estado is not None:
                estado = estado.strip().casefold()

                if estado not in ("confirmado", "autorizado", "rechazado"):
                    raise ValueError("Estado inválido.")

                query = query.filter(
                    func.lower(Estado.nombre) == estado
                )


            # Ordenamiento.

            campos_ordenables = {
                "fecha_inicio": Pedido.fecha_inicio,
                "fecha_fin": Pedido.fecha_fin,
                "estado": Estado.nombre,
                "id": Pedido.id
            }

            # Chequear que el campo para ordenar sea válido.
            if sort_by not in campos_ordenables:
                raise ValueError(f"Campo de ordenamiento inválido: {sort_by}")
            
            if order not in ("asc", "desc"):
                raise ValueError("El orden debe ser 'asc' o 'desc'")
            
            campo = campos_ordenables[sort_by] # agarro el ordenamiento que voy a usar.

            # Para ordenar por estado hay que unir con la tabla de estados (Pedido.estado es una relación, no una columna).
            if sort_by == "estado":
                query = query.join(Estado, Pedido.id_estado == Estado.id)

            if order == "asc":
                query = query.order_by(campo.asc(), Pedido.id.asc())
            else: 
                query = query.order_by(campo.desc(), Pedido.id.desc())


            # Pagnación.
            total = query.count()
            items = query.offset((page - 1) * per_page).limit(per_page).all()

            # Clase que tiene los rts de la paginación.         
            class Paginador:
                def __init__(self, items, page, total, per_page):
                    self.items = items
                    self.page = page
                    self.total = total
                    self.pages = (total + per_page - 1) // per_page
                    self.has_prev = page > 1
                    self.has_next = page < self.pages
                    self.prev_num = page - 1
                    self.next_num = page + 1
                    
                def iter_pages(self): # Esto dsp de usa en el front.
                    return range(1, self.pages + 1)
            
            return Paginador(items, page, total, per_page)
        
        except ValueError:
            raise
        
        except Exception as e:
            raise Exception(
                f"Error al obtener los pedidos paginados: {str(e)}"
            ) from e

    def obtener_pedido_por_id(self, pedido_id: int) -> Pedido:
        """
            Obtiene un pedido a partir de su ID.

            Args:
                pedido_id (int): ID del pedido que se desea consultar.

            Returns:
                Pedido: Pedido encontrado.

            Raises:
                NotFound: Si el pedido no existe o fue eliminado lógicamente.
        """

        pedido = db.session.get(Pedido, pedido_id)
        if pedido is None or pedido.borrado_logico:
            raise NotFound(f"No se encontró el pedido con id {pedido_id}")
        return pedido

    

    def _obtener_estado(self, estado_id: int) -> Estado:
        """Busca y devuelve un estado a partir de su ID."""
        estado = db.session.get(Estado, estado_id)
        if estado is None:
            raise ValueError(f"No se encontró el estado con id {estado_id}")
        return estado


    def eliminar_log_pedido(self, pedido: Pedido, usuario_id: int, permiso_token: str):
        """
            Elimina lógicamente un pedido que se encuentra en estado confirmado.

            Marca el pedido como eliminado sin borrar su registro de la base
            de datos, conservando la información histórica.

            Args:
                pedido (Pedido): Pedido que se desea eliminar.
                usuario_id (int): ID del usuario autenticado.
                permiso_token (str): Token temporal de autorización
                    para eliminar el pedido.

            Raises:
                NotFound: Si el pedido ya fue eliminado lógicamente.
                Conflict: Si el pedido no se encuentra en estado confirmado.
                ValueError: Si no se encuentra el estado asociado al pedido.
        """
        try: 

            pedido = db.session.scalar(select(Pedido).where(Pedido.id == pedido.id).with_for_update())

            if pedido is None:
                raise NotFound('El pedido no existe.')
            
            permiso = ServicioPermisosOperacion().validar_permiso(permiso_token, usuario_id, 'eliminar', pedido_id=pedido.id)

            if pedido.borrado_logico:
                raise NotFound("El pedido ya no existe como recurso activo.")
            
            # Obtengo el estado actual del pedido.
            estado = self._obtener_estado(pedido.id_estado)

            if estado is None:
                raise ValueError("El pedido tiene un estado inválido")
            
            if estado.nombre.lower() != 'confirmado':
                raise Conflict("Solo se pueden eliminar pedidos en estado 'confirmado', que no hayan sido autorizados o rechazados")
            
            pedido.borrado_logico = True
            for solicitud in pedido.solicitudes:    # asi liberan la restriccion de unicidad de solicitudes
                solicitud.borrado_logico = True

            
            ServicioPermisosOperacion().consumir_permiso(permiso)

            db.session.commit()

            current_app.logger.info(
                "Pedido %s eliminado lógicamente",
                pedido.id
            )
                 
        except Exception as e:
            db.session.rollback()
            raise # raise solo vuelve a lanzar la excepción original, sin cambiar el tipo.