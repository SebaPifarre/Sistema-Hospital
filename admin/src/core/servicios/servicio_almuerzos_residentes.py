from datetime import date, datetime, timedelta

from flask import current_app
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import Conflict

from src.core.database import db
from src.core.servicios.comidas_asignadas import comidas_asignadas
from src.core.modelos.servicios_related.pedido import Pedido
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.servicios_related.estados import Estado
from src.core.modelos.servicios_related.perioricidad import Periodicidad
from src.core.modelos.servicios_related.tipos_solicitud import TipoSolicitud
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.personal_hospital_related.tipos_personal_hospital import TipoPersonalHospital


def _a_fecha(valor) -> date:
    """Normaliza a date un valor que la base devuelve como datetime (fecha_para_retiro y fecha_inicio son DateTime)."""
    return valor.date() if isinstance(valor, datetime) else valor


class ServicioAlmuerzosResidentes:
    """
    Genera los almuerzos de los residentes.

    Para cada fecha de un rango, crea o completa el pedido diario del sector
    Residentes con una solicitud de almuerzo ya autorizada por cada residente
    activo. Omite a los excluidos y a quienes ya tengan el almuerzo de esa
    fecha en algún pedido. No consume cupos.
    """

    def generar(self, usuario_id: int, inicio: date, fin: date, excluir: set[int]) -> dict:
        """
        Genera los almuerzos de los residentes para un rango de fechas.

        Todo el rango se procesa en una sola transacción: se genera todo o nada.

        Args:
            usuario_id (int): ID del usuario que realiza la generación.
            inicio (date): Primera fecha del rango.
            fin (date): Última fecha del rango (inclusive).
            excluir (set[int]): IDs de las personas a excluir.

        Returns:
            dict: {"generados": int, "omitidos": list[dict]} donde cada omitido
            tiene person_id, nombre, apellido, fecha, motivo y detalle.

        Raises:
            ValueError: Si no existe el sector Residentes o algún id de
                excluir no corresponde a un residente activo.
            RuntimeError: Si faltan datos precargados (estados, tipos, etc.).
        """

        session = db.session
        try:
            sector = session.scalar(
                select(Sector).where(
                    Sector.es_residentes.is_(True),
                    Sector.activo.is_(True),
                    Sector.borrado_logico.is_(False),
                )
            )
            if sector is None:
                raise ValueError("No existe el sector Residentes.")

            # Bloqueo el sector: dos generaciones simultáneas no duplican pedidos ni solicitudes.
            session.execute(
                select(Sector.id).where(Sector.id == sector.id).with_for_update()
            ).all()

            residentes = self._residentes_activos(session)

            no_residentes = excluir - {persona.id for persona in residentes}
            if no_residentes:
                raise ValueError(
                    f"Las siguientes personas no son residentes activos: {sorted(no_residentes)}"
                )

            id_almuerzo = self._id(session, TipoDeComida, TipoDeComida.tipo, "almuerzo")
            id_autorizado = self._id(session, Estado, Estado.nombre, "autorizado")
            id_rechazado = self._id(session, Estado, Estado.nombre, "rechazado")
            id_diaria = self._id(session, Periodicidad, Periodicidad.nombre, "diaria")
            id_residente = self._id(session, TipoSolicitud, TipoSolicitud.nombre, "residente")

            asignados = self._almuerzos_asignados(session, residentes, inicio, fin, id_almuerzo, id_rechazado)
            pedidos = self._pedidos_residentes(session, sector.id, inicio, fin)

            # Último orden usado en el pedido de cada fecha; las nuevas solicitudes siguen desde ahí.
            ultimo_orden = {
                fecha: max((solicitud.orden for solicitud in pedido.solicitudes), default=0)
                for fecha, pedido in pedidos.items()
            }

            generados = 0
            omitidos = []

            for fecha in self._rango(inicio, fin):
                for persona in residentes:
                    motivo, detalle = self._motivo_omision(persona, fecha, excluir, asignados)

                    if motivo is not None:
                        omitidos.append({
                            "person_id": persona.id,
                            "nombre": persona.nombre,
                            "apellido": persona.apellido,
                            "fecha": fecha.isoformat(),
                            "motivo": motivo,
                            "detalle": detalle,
                        })
                        continue

                    # Si ya hay pedido de Residentes para ese día lo completo; si no, lo creo.
                    pedido = pedidos.get(fecha)
                    if pedido is None:
                        pedido = Pedido(
                            id_periodicidad=id_diaria,
                            id_sector=sector.id,
                            id_estado=id_autorizado,
                            fecha_inicio=fecha,
                            fecha_fin=fecha,
                            borrado_logico=False,
                        )
                        session.add(pedido)
                        pedidos[fecha] = pedido

                    ultimo_orden[fecha] = ultimo_orden.get(fecha, 0) + 1

                    pedido.solicitudes.append(
                        Solicitud(
                            id_sector=sector.id,
                            id_personal=persona.id,
                            id_tipo_comida=id_almuerzo,
                            id_menu=persona.menu_id,
                            id_estado=id_autorizado,
                            id_tipo_solicitud=id_residente,
                            fecha_para_retiro=fecha,
                            orden=ultimo_orden[fecha],
                        )
                    )
                    generados += 1

            session.commit()

        except IntegrityError:
            # El índice único de solicitudes saltó: otra operación asignó comidas a la vez.
            session.rollback()
            raise Conflict(
                "Otra operación asignó comidas a los mismos residentes al mismo tiempo. Volvé a intentar."
            )

        except Exception:
            session.rollback()
            raise

        # Registro de quién y cuándo (el formato del log ya incluye fecha y hora).
        current_app.logger.info(
            "Almuerzos de residentes generados por el usuario %s para %s a %s: %s generados, %s omitidos",
            usuario_id, inicio, fin, generados, len(omitidos),
        )

        return {"generados": generados, "omitidos": omitidos}


    def _residentes_activos(self, session) -> list[Personal]:
        """Obtiene el personal activo de tipo Residente, sin importar su sector."""

        return session.scalars(
            select(Personal)
            .where(
                Personal.tipo_personal.has(func.lower(TipoPersonalHospital.nombre) == "residente"),
                Personal.activo.is_(True),
                Personal.borrado_logico.is_(False),
            )
            .order_by(Personal.apellido, Personal.nombre)
        ).all()


    def _almuerzos_asignados(self, session, residentes: list[Personal], inicio: date, fin: date,
                             id_almuerzo: int, id_rechazado: int) -> dict:
        """
        Obtiene los almuerzos vigentes de los residentes en el rango, en cualquier sector.

        Cuentan todos los no borrados, también los rechazados (así lo exige el
        índice único de solicitudes). Devuelve {(id_personal, fecha): (sector, rechazada)}.
        """

        filas = comidas_asignadas(
            session, [persona.id for persona in residentes], inicio, fin, [id_almuerzo], id_rechazado
        )

        # Por el índice único hay como máximo uno por persona y fecha.
        return {
            (id_personal, fecha): (sector, rechazada)
            for id_personal, fecha, _, sector, rechazada in filas
        }

        return asignados


    def _pedidos_residentes(self, session, sector_id: int, inicio: date, fin: date) -> dict:
        """Obtiene los pedidos existentes del sector Residentes en el rango: {fecha: Pedido}."""

        pedidos = session.scalars(
            select(Pedido).where(
                Pedido.id_sector == sector_id,
                Pedido.fecha_inicio >= inicio,
                Pedido.fecha_inicio < fin + timedelta(days=1),
                Pedido.borrado_logico.is_(False),
            )
        )

        return {_a_fecha(pedido.fecha_inicio): pedido for pedido in pedidos}


    def _motivo_omision(self, persona: Personal, fecha: date, excluir: set[int], asignados: dict):
        """Devuelve (motivo, detalle) si hay que omitir a la persona en esa fecha, o (None, None)."""

        if persona.id in excluir:
            return "excluido", "Excluido en la generación."

        asignado = asignados.get((persona.id, fecha))
        if asignado is None:
            return None, None

        sector, rechazada = asignado
        estado = " rechazado" if rechazada else ""

        if sector.es_residentes:
            return "ya_generado", f"Ya tiene el almuerzo{estado} en el pedido de Residentes."

        return "asignado_en_otro_sector", f"Ya tiene el almuerzo{estado} en {sector.nombre}."


    def _rango(self, inicio: date, fin: date):
        """Genera las fechas comprendidas entre dos fechas, incluyendo ambos extremos."""

        for n in range((fin - inicio).days + 1):
            yield inicio + timedelta(days=n)


    def _id(self, session, modelo, columna, nombre: str) -> int:
        """Busca el ID de un dato precargado por nombre. Si falta, es un problema del sistema."""

        identificador = session.scalar(
            select(modelo.id).where(func.lower(columna) == nombre)
        )
        if identificador is None:
            raise RuntimeError(f"Falta en la base: {modelo.__name__}={nombre!r}")

        return identificador
