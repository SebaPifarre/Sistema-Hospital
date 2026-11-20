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

    def crear_permiso(
        self,
        usuario_id: int,
        operacion: str,
        fecha_inicio: date | None = None,
        fecha_fin: date | None = None,
        pedido_id: int | None = None
    ) -> PermisoOperacionPedido:

        if operacion not in {"crear", "modificar", "eliminar"}:
            raise BadRequest("La operación solicitada no es válida.")

        usuario = db.session.get(Usuario, usuario_id)

        if usuario is None or usuario.sector_id is None:
            raise Forbidden("El usuario no tiene un sector asignado.")

        if operacion == "crear":

            if pedido_id is not None:
                raise BadRequest("No se debe indicar un pedido al crear.")

            if fecha_inicio is None:
                raise BadRequest("Debe indicar la fecha del pedido.")

            if fecha_fin is None:
                fecha_fin = fecha_inicio

            if (
                not isinstance(fecha_inicio, date)
                or not isinstance(fecha_fin, date)
                or fecha_fin < fecha_inicio
            ):
                raise BadRequest("El rango de fechas no es válido.")

        else:

            if pedido_id is None:
                raise BadRequest("Debe indicar el pedido.")

            pedido = db.session.get(Pedido, pedido_id)

            if pedido is None or pedido.borrado_logico:
                raise NotFound("El pedido no existe.")

            if pedido.id_sector != usuario.sector_id:
                raise Forbidden("El pedido no pertenece a tu sector.")

            if pedido.estado.nombre.casefold() != "confirmado":
                raise Conflict("El pedido ya fue autorizado o rechazado.")

            fecha_inicio = pedido.fecha_inicio.date()
            fecha_fin = fecha_inicio

        config = db.session.get(Mantenimiento, 1)

        if config is None:
            raise RuntimeError("No existe la configuración del sistema.")

        ahora = ahora_local()

        fecha_corte = fecha_inicio - timedelta(days=1)

        momento_corte = datetime.combine(
            fecha_corte,
            config.horario_corte_pedido,
            tzinfo=ZONA_LOCAL
        )

        if ahora > momento_corte:
            raise Conflict("El horario de corte ya venció.")

        vencimiento = momento_corte + timedelta(minutes=10)

        permiso = PermisoOperacionPedido(
            token=secrets.token_hex(32),
            usuario_id=usuario_id,
            operacion=operacion,
            pedido_id=pedido_id,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            fecha_apertura=ahora,
            fecha_corte=momento_corte,
            fecha_vencimiento=vencimiento,
            estado="activo"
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
        ahora = ahora_local()

        vencimiento = permiso.fecha_vencimiento

        if vencimiento.tzinfo is None:
            vencimiento = vencimiento.replace(tzinfo=ZONA_LOCAL)

        if ahora > vencimiento:
            raise Conflict("El plazo para realizar la operación ha vencido.")

        # Comprobar el pedido o las fechas.
        if operacion == "crear":

            if (
                permiso.pedido_id is not None
                or permiso.fecha_inicio != fecha_inicio
                or permiso.fecha_fin != fecha_fin
            ):
                raise Forbidden(
                    "El permiso no corresponde a las fechas solicitadas."
                )

        elif operacion in {"modificar", "eliminar"}:

            if pedido_id is None or permiso.pedido_id != pedido_id:
                raise Forbidden(
                    "El permiso no corresponde al pedido solicitado."
                )

        else:
            raise BadRequest("La operación indicada no es válida.")

        return permiso


    def cancelar_permiso(self, token: str, usuario_id: int) -> None:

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

        if permiso.estado != "activo":
            raise Conflict(
                "El permiso ya fue utilizado o cancelado."
            )

        permiso.estado = "utilizado"

        db.session.flush()