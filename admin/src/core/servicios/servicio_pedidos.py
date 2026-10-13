from collections import defaultdict
from datetime import date, timedelta
from venv import logger
from sqlalchemy import func, select
from src.core.database import db

from werkzeug.exceptions import NotFound, Conflict, Forbidden

from sqlalchemy.exc import IntegrityError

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


class ServicioPedido: # aca el modelo se comunica con la bd

    # En cuanto a la session:
    # Los métodos públicos del servicio obtienen la sesión mediante db.session, 
    # mientras que los métodos auxiliares reciben esa sesión como parámetro.

    def _es_residente(self, persona: Personal) -> bool:
        if persona.tipo_personal == "Residente":
            return True
        return False
        
        
    def _chequear_personal(self, session, solicitudes: list[dict], sector) -> dict[int, Personal]:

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
    

    def _mapear_tipos_comida(self, session, nombres_tipos: set[str]) -> dict[str, int]:
        # Traducir nombres de comida a  ids de la tabla.
        tipos = {}
        for t in session.scalars(select(TipoDeComida)):
            tipos[t.tipo.lower()] = t.id 
            # {"desayuno": 1, "almuerzo": 2, "merienda": 3, "cena": 4}

        return tipos
    

    def _id_por_nombre(self, session, modelo_dnd_buscar, columna_q_contiene_nom, valor: str) -> int:
        # Ret el id de un reg buscándolo por nombre.
        identificador = session.scalar(
            select(modelo_dnd_buscar.id).where(
                func.lower(columna_q_contiene_nom) == valor.lower())
        )
        if identificador is None:
            # Falta un dato precargado (es problema del sistema)
            raise RuntimeError(f"Falta en la base: {modelo_dnd_buscar.__name__}={valor!r}")
        return identificador


    def _bloquear_sector(self, session, sector_id: int) -> None:
        # Esta funcion es para evitar problemas de concurrencia cuando dos usuarios crean pedidos para el mismo sector al mismo tiempo.
        
        session.execute(
            select(Sector.id)
            .where(Sector.id == sector_id)
            .with_for_update()
        ).all()
    

    def _cupos_bloqueados(self, session, id_sector: int, ids_comida: list[int]) -> dict[int, int]:
        cupos = session.scalars(
            select(Cupo) # Traigo las filas de cupos del sector y de los tipos de comida que me interesan.
            .where(Cupo.id_sector == id_sector, Cupo.id_tipo_comida.in_(ids_comida))
            .order_by(Cupo.id)         
            .with_for_update()         # Bloquea las filas de cupos para que nadie más pueda leerlas ni escribirlas hasta que se haga commit o rollback. 
        ).all()

        # La clave es el id del tipo de comida, el valor es el cupo asignado.
        resultado = {c.id_tipo_comida: c.cantidad_de_comensales for c in cupos}
        if set(ids_comida) - resultado.keys(): # 
            raise ValueError("No hay cupo configurado para una o más comidas del sector.")


        if any(cantidad < 0 for cantidad in resultado.values()):
            raise RuntimeError("Hay cupos negativos configurados en la base de datos.")
        
        return resultado 
    

    def _regulares_usados(self, session, id_sector, desde, hasta, ids_comida, id_regular, id_rechazado):
        # Cuenta solicitudes regulares ya existentes por fecha, tipo de comida
        filas = session.execute(
            select(Solicitud.fecha_para_retiro, Solicitud.id_tipo_comida, func.count()) # func.count() es el COUNT(*) de sql.
            .where(
                Solicitud.id_sector == id_sector, # solo las del id de ese sector.
                Solicitud.fecha_para_retiro.between(desde, hasta),
                Solicitud.id_tipo_comida.in_(ids_comida), # solo las comidas del pedido.
                Solicitud.id_tipo_solicitud == id_regular, 
                Solicitud.id_estado != id_rechazado,     # lo rechazado no ocupa cupo
                Pedido.borrado_logico.is_(False),
            )
            .group_by(Solicitud.fecha_para_retiro, Solicitud.id_tipo_comida) # junta las filas iguales y cuenta cuántas hay en cada grupo.
        )
        # dict final usa tupla como clave.
        return {(fecha, comida): n for fecha, comida, n in filas}
    


    def _rango(self, desde: date, hasta: date):
        # Genera cada día entre desde y hasta, ambos inclusive, para poder iterar.
        for n in range((hasta - desde).days + 1):
            yield desde + timedelta(days=n) # yield -> como un return que guarda contexto. 
                                            # timedelta -> representa una duración o un intervalo de tiempo.


    def _existe_pedido_en_rango(self, session, sector_id, inicio, fin) -> bool:

        pedido_id = session.scalar(
            select(Pedido.id).where(
                Pedido.id_sector == sector_id,

                # Los rangos de fechas se superponen.
                Pedido.fecha_inicio <= fin,
                Pedido.fecha_fin >= inicio,

                # Solo considero los pedidos no eliminados.
                Pedido.borrado_logico.is_(False)
            ).limit(1)
        )

        return pedido_id is not None
        
        
    def crear_pedido(self, usuario_id: int, sector_id: int, datos: dict) -> Pedido:

        # Crea un pedido con todas sus solic. asociadas.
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

            if not isinstance(inicio, date) or not isinstance(fin, date) or fin < inicio:
                raise ValueError("Fechas inválidas")

            if not solicitudes:
                raise ValueError("Se requere al menos una solicitud")
            
            self._bloquear_sector(session, sector_id)
            if self._existe_pedido_en_rango(session, sector_id, inicio, fin):
                raise Conflict("Ya existe un pedido activo para ese sector en esas fechas.")
            
            personas = self._chequear_personal(session, solicitudes, sector)
            
            # Quiero para cada comida del pedido, su id y sus soli.
            nombres_comidas = {soli["tipo_comida"] for soli in solicitudes}
            mapa_comidas = self._mapear_tipos_comida(session, nombres_comidas)

            # Hay que agrupar las solicitudes según su tipo de comida.
            por_comida = defaultdict(list) # Al acceder a una clave que no existe, crea automáticamente una lista vacía para esa clave.

            for soli in solicitudes:
                # Obtener nombre de la comida.
                nom_comida = soli["tipo_comida"].lower()

                # Buscar su id en el mapa.
                id_comida = mapa_comidas[nom_comida]

                # Agrego la soli a la lista correspondiente.
                por_comida[id_comida].append(soli)

            ids_comidas = sorted(por_comida.keys()) # Obtener lista ordenada de los ids de las comidas que aparecen en el pedido.

            id_perioricidad = self._id_por_nombre(session, Periodicidad, Periodicidad.nombre, datos["periodicidad"])
            id_confirmado = self._id_por_nombre(session, Estado, Estado.nombre, "confirmado")
            id_rechazado = self._id_por_nombre(session, Estado, Estado.nombre, "rechazado")
            id_regular = self._id_por_nombre(session, TipoSolicitud, TipoSolicitud.nombre, "regular")
            id_excepcion = self._id_por_nombre(session, TipoSolicitud, TipoSolicitud.nombre, "excepcion")

            cupos = self._cupos_bloqueados(session, sector.id, ids_comidas)
            usados = self._regulares_usados(
                session, sector.id, inicio, fin,
                ids_comidas, id_regular, id_rechazado,
            )

            # Armo pedido
            pedido = Pedido(
                id_perioricidad = id_perioricidad,
                id_sector = sector.id,
                id_estado = id_confirmado,
                id_usuario = usuario.id,
                fecha_inicio = inicio,
                fecha_fin = fin,
                borrado_logico = False
            )

            combinaciones = set()

            # Crear solicitudes por cada combinación de fecha, comida y persona.
            for fecha in self._rango(inicio, fin):
                for id_comida, items in por_comida.items(): # pcada comida del pedido, con la lista de solicitudes de esa comida

                    # Calcular cuánto del cupo queda.
                    restantes = max(cupos.get(id_comida, 0) - usados.get((fecha, id_comida), 0), 0)

                    for item in items:
                        persona_id = item["id_personal"]
                        clave = (persona_id, sector.id, fecha, id_comida)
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
                                id_menu = personas[persona_id].id_menu, 
                                id_estado = id_confirmado,
                                id_tipo_solicitud = id_regular if es_regular else id_excepcion,
                                fecha_para_retiro = fecha,
                            )
                        )

            session.add(pedido)
            session.flush() # Ejecuta los INSERT;

            session.commit() # Confirma los cambios.
            return pedido
        
        except IntegrityError:
            session.rollback()
            raise 

        except Exception:
            session.rollback()
            raise


    def obtener_pedidos_paginados(self, page: int, sort_by: str, order: str, sector_id: int):
        try:
            per_page = 25

            # Validar que el número de página sea válido.
            if type(page) is not int or page < 1:
                raise ValueError("El número de página debe ser mayor o igual a 1.")


            # Agarro solo los pedidos del sector.
            query = db.session.query(Pedido).filter(
                Pedido.id_sector == sector_id
            )


            campos_ordenables = {
                "fecha_inicio": Pedido.fecha_inicio,
                "fecha_fin": Pedido.fecha_fin,
                "estado": Pedido.estado,
                "id": Pedido.id
            }

            # Chequear que el campo para ordenar sea válido.
            if sort_by not in campos_ordenables:
                raise ValueError(f"Campo de ordenamiento inválido: {sort_by}")
            
            if order not in ("asc", "desc"):
                raise ValueError("El orden debe ser 'asc' o 'desc'")
            
            campo = campos_ordenables[sort_by] # agarro el ordenamiento que voy a usar.
            
            if order == "asc":
                query = query.order_by(campo.asc())
            else: 
                query = query.order_by(campo.desc())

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
        pedido = db.session.get(Pedido, pedido_id)
        if pedido is None or pedido.borrado_logico:
            raise NotFound(f"No se encontró el pedido con id {pedido_id}")
        return pedido


    def puede_operar(self, id_user: int, id_sector: int) -> bool:
        # Chequear que el usuario sea jefe de servicio de ese sector.
        user = db.session.get(Usuario, id_user)
        if user is None:
            raise ValueError(f"Usuario con id {id_user} no encontrado.")
        
        if user.tipo_usuario.nombre.casefold() != "jefe de servicio":
            return False
        
        if user.sector_id != id_sector:
            return False
        
        return True
    

    def obtener_sector_por_usuario(self, usuario_id: int) -> int: # Retorno el id del sector.
        try:
            id_sector = db.session.scalar(
                select(Usuario.sector_id).where(Usuario.id == usuario_id)
            )

            if id_sector is None:
                raise ValueError(f"Usuario con id {usuario_id} no encontrado o no tiene sector asignado.")
            else:
                return id_sector
            
        except ValueError as ve:
            raise ve

        except Exception as e:
            raise Exception(f"Error al obtener el sector del usuario: {str(e)}")
    
    def _obtener_estado(self, estado_id: int) -> Estado:
        estado = db.session.get(Estado, estado_id)
        if estado is None:
            raise ValueError(f"No se encontró el estado con id {estado_id}")
        return estado

    def eliminar_log_pedido(self, pedido: Pedido):
        try: 
            if pedido.borrado_logico:
                raise NotFound("El pedido ya no existe como recurso activo.")
            
            # Obtengo el estado actual del pedido.
            estado = self._obtener_estado(pedido.id_estado)

            if estado is None:
                raise ValueError("El pedido tiene un estado inválido")
            
            if estado.nombre.lower() != 'confirmado':
                raise Conflict("Solo se pueden eliminar pedidos en estado 'confirmado', que no hayan sido autorizados o rechazados")
            
            pedido.borrado_logico = True
            db.session.commit()
                 
        except Exception as e:
            db.session.rollback()
            raise # raise solo vuelve a lanzar la excepción original, sin cambiar el tipo.