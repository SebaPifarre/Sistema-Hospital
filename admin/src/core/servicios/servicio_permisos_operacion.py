"""Permisos de formularios de pedidos con diez minutos de gracia tras el corte."""

import secrets

from datetime import date, datetime, timedelta

from sqlalchemy import select

from werkzeug.exceptions import BadRequest, Conflict, Forbidden, NotFound

from src.core.database import db
from src.core.modelos.configuracion.mantenimiento import Mantenimiento
from src.core.modelos.usuario_related.usuarios import Usuario
from src.core.modelos.servicios_related.pedido import Pedido
from src.core.modelos.servicios_related.permiso_operacion_pedido import PermisoOperacionPedido
from src.core.utils.hora_local import ahora_local, ZONA_LOCAL

class ServicioPermisosOperacion:
    """Emite y consume permisos de un solo uso sin modificar la lógica de pedidos."""

    @staticmethod
    def _fecha_corte(fecha_pedido: date, horario) -> datetime:
        """Calcula el límite argentino del día anterior a la fecha del pedido."""
        return datetime.combine(fecha_pedido - timedelta(days=1), horario, tzinfo=ZONA_LOCAL)

    @staticmethod
    def _normalizar_fecha(fecha):
        """Convierte columnas DateTime de Pedido a date para comparar cortes."""
        return fecha.date() if isinstance(fecha, datetime) else fecha

    def _horario(self):
        """Recupera la configuración vigente del horario de corte."""
        config = db.session.get(Mantenimiento, 1)
        if config is None or config.horario_corte_pedido is None:
            raise RuntimeError('No existe un horario de corte configurado.')
        return config.horario_corte_pedido



    def crear_permiso(
        self,
        usuario_id: int,
        operacion: str,
        fecha_inicio: date | None = None,
        fecha_fin: date | None = None,
        pedido_id: int | None = None
    ) -> PermisoOperacionPedido:

        """Autoriza abrir un formulario antes del corte; no permite abrirlo durante la gracia.

        Para crear, el permiso no fija fechas: el formulario aún no las eligió. Al
        guardar se exige que la fecha elegida estuviera habilitada al abrirlo.
        """


        if operacion not in {'crear', 'modificar', 'eliminar'}:
            raise BadRequest('La operación solicitada no es válida.')
        
        usuario = db.session.get(Usuario, usuario_id)

        if usuario is None or usuario.sector_id is None:
            raise Forbidden('El usuario no tiene un sector asignado.')
        
        ahora = ahora_local()
        horario = self._horario()

        if operacion == 'crear':
            if pedido_id is not None:
                raise BadRequest('No se debe indicar un pedido al crear.')
            
            # Para habilitar un formulario nuevo debe poder cargarse, al menos, mañana.
            fecha_inicio = ahora.date() + timedelta(days=1)
            fecha_fin = fecha_inicio
        else:
            if pedido_id is None:
                raise BadRequest('Debe indicar el pedido.')
            pedido = db.session.get(Pedido, pedido_id)

            if pedido is None or pedido.borrado_logico:
                raise NotFound('El pedido no existe.')
            
            if pedido.id_sector != usuario.sector_id:
                raise Forbidden('El pedido no pertenece a tu sector.')
            
            if pedido.estado.nombre.casefold() != 'confirmado':
                raise Conflict('Solo se pueden gestionar pedidos confirmados.')
            
            fecha_inicio = self._normalizar_fecha(pedido.fecha_inicio)
            fecha_fin = fecha_inicio

        corte = self._fecha_corte(fecha_inicio, horario)

        # Sin fecha elegida no bloqueamos el alta: quizás se soliciten días futuros.
        # Al guardar se comprueba la fecha elegida contra la apertura real.
        if operacion != 'crear' and ahora > corte:
            raise Conflict('El horario de corte ya venció para abrir esta operación.')
        
        permiso = PermisoOperacionPedido(
            token=secrets.token_hex(32), usuario_id=usuario_id,
            operacion=operacion, pedido_id=pedido_id,
            fecha_inicio=fecha_inicio, fecha_fin=fecha_fin,
            fecha_apertura=ahora, fecha_corte=corte,
            fecha_vencimiento=corte + timedelta(minutes=10), estado='activo'
        )
        db.session.add(permiso)
        db.session.commit()
        return permiso



    def validar_permiso(
        self,
        token: str,
        usuario_id: int,
        operacion: str,
        pedido_id: int | None = None,
        fecha_inicio: date | None = None,
        fecha_fin: date | None = None
    ) -> PermisoOperacionPedido:

        """Bloquea el permiso hasta el commit del pedido y comprueba su vigencia.

        El llamador debe consumir el permiso y confirmar TODO en una transacción.
        No ejecutar commit entre esta validación y la operación del pedido.
        """



        session = db.session

        # Buscar el permiso y bloquearlo.
        permiso = session.scalar(
            select(PermisoOperacionPedido)
            .where(PermisoOperacionPedido.token == token)
            .with_for_update()
        )

        if permiso is None:
            raise Forbidden("El permiso de operación no existe.")

        # Comprobar que pertenece al usuario.
        if permiso.usuario_id != usuario_id:
            raise Forbidden("El permiso no pertenece al usuario.")

        # Comprobar que corresponde a la operación.
        if permiso.operacion != operacion:
            raise Forbidden("El permiso no corresponde a esta operación.")

        # Comprobar que continúa activo.
        if permiso.estado != "activo":
            raise Conflict("El permiso ya fue utilizado o cancelado.")

        # Comprobar que todavía no venció.
        # Obtengo el momento actual.
        ahora = ahora_local()

        # Compruebo las fechas o el pedido según la operación.
        if operacion == "crear":

            # El permiso de creación no está asociado a fechas fijas.
            # El usuario selecciona las fechas después de abrir el formulario.
            if (
                permiso.pedido_id is not None
                or not isinstance(fecha_inicio, date)
                or not isinstance(fecha_fin, date)
                or fecha_fin < fecha_inicio
            ):
                raise BadRequest("El rango de fechas no es válido.")

            # Calculo el horario de corte de la fecha seleccionada.
            corte = self._fecha_corte(
                fecha_inicio,
                self._horario()
            )

            # Recupero cuándo se abrió el formulario.
            apertura = permiso.fecha_apertura

            if apertura.tzinfo is None:
                apertura = apertura.replace(tzinfo=ZONA_LOCAL)

            # El formulario debía haberse abierto antes del corte.
            if apertura > corte:
                raise Conflict(
                    "La fecha solicitada ya estaba cerrada al abrir el formulario."
                )

            # El vencimiento corresponde a la fecha realmente solicitada.
            vencimiento = corte + timedelta(minutes=10)

        elif operacion in {"modificar", "eliminar"}:

            # Compruebo que el permiso corresponde al pedido.
            if pedido_id is None or permiso.pedido_id != pedido_id:
                raise Forbidden(
                    "El permiso no corresponde al pedido solicitado."
                )

            # Para modificar o eliminar, el permiso ya tiene
            # el vencimiento correcto del pedido.
            vencimiento = permiso.fecha_vencimiento

            if vencimiento.tzinfo is None:
                vencimiento = vencimiento.replace(tzinfo=ZONA_LOCAL)

        else:
            raise BadRequest("La operación indicada no es válida.")

        # Compruebo el vencimiento después de calcularlo
        # según el tipo de operación.
        if ahora > vencimiento:
            raise Conflict(
                "Terminó el período de gracia para guardar los cambios."
            )

        return permiso
        

    def cancelar_permiso(self, token: str, usuario_id: int) -> None:
        """Cancela un permiso activo propio; llamadas repetidas no alteran su estado."""

        session = db.session

        try:
            permiso = session.scalar(
                select(PermisoOperacionPedido)
                .where(PermisoOperacionPedido.token == token)
                .with_for_update()
            )

            if permiso is None:
                raise NotFound("El permiso no existe.")

            if permiso.usuario_id != usuario_id:
                raise Forbidden("El permiso no pertenece al usuario.")

            if permiso.estado != "activo":
                return

            permiso.estado = "cancelado"

            session.commit()

        except Exception:
            session.rollback()
            raise


    def consumir_permiso(self, permiso: PermisoOperacionPedido) -> None:
        """Marca como usado el permiso bloqueado, sin confirmar la transacción."""

        if permiso.estado != "activo":
            raise Conflict(
                "El permiso ya fue utilizado o cancelado."
            )

        permiso.estado = "utilizado"

        db.session.flush()