from src.core.modelos.servicios_related.entregas import Entrega
from src.core.modelos.servicios_related.estados import Estado
from src.core.servicios.servicio_tipo_comida import ServicioTipoComida
from src.core.servicios.servicio_solicitudes import ServicioSolicitud
from src.core.modelos.comida_menu_related.menus import Menu
from src.core.database import db
from src.core.modelos.servicios_related.solicitudes import Solicitud
from sqlalchemy import exists, select, update, func, or_, cast, Date
from sqlalchemy.orm import selectinload
from datetime import date
from src.core.utils.hora_local import NOMBRE_ZONA_LOCAL
from werkzeug.exceptions import Conflict

FILTROS_PERMITIDOS = {
    # el dia de la entrega es el dia en hora local (created_at se guarda con zona horaria)
    'fecha': lambda v: cast(func.timezone(NOMBRE_ZONA_LOCAL, Entrega.created_at), Date) == v,
    'tipo_comida_id': lambda v: Entrega.id_tipo_comida == v,  
    'id_sector': lambda v: exists().where(Solicitud.id_entrega == Entrega.id, Solicitud.id_sector == v),
    'usuario_que_entrega': lambda v: Entrega.usuario_que_entrega == v,
    }

AUTORIZADO = "autorizado"

class servicio_entregas:
    """
    Gestion de las operaciones relacionadas con las entregas de comidas.

    Permite consultar entregas, registrar nuevas entregas realizadas
    por el Sector Comedor y calcular el resumen de comidas autorizadas
    contra comidas entregadas.

    Al registrar una entrega, marca como entregadas las solicitudes
    nominadas de las personas incluidas.
    """

    def existe_entrega(id_entrega) -> bool:
        """
        Verifica si existe una entrega con el identificador del parametro.

        Args:
            id_entrega (int): Identificador de la entrega.

        Returns:
            bool: True si la entrega existe, False en caso contrario.
        """
        return db.session.get(Entrega,id_entrega) is not None

    def obtener_entrega_id(id_entrega) -> Entrega:
        """
        Obtiene una entrega a partir de su id.

        Args:
            id_entrega (int): Identificador de la entrega que se desea consultar.

        Returns:
            Entrega | None: La entrega encontrada o None si no existe.
        """
        entrega = db.session.get(Entrega, id_entrega)
        return entrega

    def obtener_entregas_paginadas(filtros:dict,pagina=1, por_pagina=25):
        """
        Obtiene un listado paginado de entregas, aplicando los filtros de búsqueda.

        Los filtros son opcionales y permiten buscar entregas por fecha,
        tipo de comida y sector. Los filtros con valor None o que no estén
        permitidos se ignoran. Los resultados se ordenan por fecha de creación.

        Args:
            filtros (dict): Filtros a aplicar ('fecha', 'tipo_comida_id', 'id_sector').
            pagina (int): Número de página solicitada.
            por_pagina (int): Cantidad máxima de entregas por página.

        Returns:
            tupla: Una tupla que contiene:
                - entregas (lista<Entrega>): Entregas de la página solicitada.
                - total (int): Cantidad total de entregas que cumplen los filtros.
        """
        # devuelve una máscara de bits por cada filtro
        condiciones = [FILTROS_PERMITIDOS[campo](valor) for campo, valor in filtros.items()
                    if valor is not None and campo in FILTROS_PERMITIDOS]
        # las entregas anuladas no se listan, salvo que se pidan (filtro incluir_anuladas)
        if not filtros.get('incluir_anuladas'):
            condiciones.append(Entrega.anulada.is_(False))

        # Como no pide un orden voy a ordenar por fecha de creación
        columna_orden, columna_desempate = (Entrega.created_at, Entrega.id)

        consulta = select(Entrega).where(*condiciones).order_by(columna_orden,columna_desempate)

        # Calcular el total de resultados 
        # order_by(None) quita el ordenamiento temporalmente para hacer el count() más rápido.
        total_resultados = db.session.scalar(
            select(func.count()).select_from(consulta.order_by(None).subquery())
        )

        # 3. Aplicar paginación (offset y limit).
        offset = (pagina - 1) * por_pagina
        # to_dict() usa las personas, su menu y el responsable: los traigo en pocas consultas
        # en lugar de una por cada persona de cada entrega
        entregas_paginadas = db.session.scalars(
            consulta.options(
                selectinload(Entrega.solicitudes).selectinload(Solicitud.personal),
                selectinload(Entrega.solicitudes).selectinload(Solicitud.menu),
                selectinload(Entrega.responsable),
            ).offset(offset).limit(por_pagina)
            ).all()
        
    # 4. Retornar la lista de entregas y el número total.
        return entregas_paginadas, total_resultados


    def anular_entrega(entrega, id_usuario) -> Entrega:
        """
        Anula una entrega cargada por error.

        La marca como anulada (con quién y cuándo), guarda las personas que tenía y deja sus
        solicitudes otra vez sin entregar, para que esas comidas se puedan volver a entregar.
        Todo en una sola transacción. La marca se hace con un UPDATE condicional: si dos personas
        la anulan a la vez, solo una lo logra.

        Args:
            entrega (Entrega): La entrega a anular, ya validada.
            id_usuario (int): Usuario que la anula.

        Returns:
            Entrega: La entrega anulada.

        Raises:
            Conflict: Si la entrega ya estaba anulada.
        """
        personas = entrega.personas_actuales()
        resultado = db.session.execute(
            update(Entrega)
            .where(Entrega.id == entrega.id, Entrega.anulada.is_(False))
            .values(anulada=True, anulada_en=func.now(), usuario_que_anula=id_usuario,
                    personas_anuladas=personas)
        )
        if resultado.rowcount == 0:
            db.session.rollback()
            raise Conflict("La entrega ya fue anulada.")
        db.session.execute(update(Solicitud).where(Solicitud.id_entrega == entrega.id).values(id_entrega=None))
        db.session.commit()
        db.session.refresh(entrega)
        return entrega

    def registrar_entrega(datos, usuario_que_entrega) -> Entrega:
        """
        Registra una nueva entrega de comidas y las personas que la reciben.

        Crea la entrega, asocia a cada persona mediante la tabla intermedia
        y marca su solicitud nominada como entregada, para que la
        comida no se retire dos veces. Todo se guarda en una única transacción.

        Args:
            datos (dict): Datos validados de la entrega (personas, tipo de comida,
                fecha y responsable: id_responsable o responsable_dni/nombre/apellido).
            usuario_que_entrega (int): Identificador del usuario del Sector Comedor
                que registra la entrega.

        Returns:
            Entrega: La entrega creada.

        Raises:
            Conflict: Si otra entrega marcó la solicitud de alguna persona
            mientras se registraba esta (retiros simultáneos). No se guarda nada.

        Notes:
            Supone que los datos ya fueron validados por validador_entrega,
            ya que necesita que cada persona tenga una solicitud nominada.
        """
        personas = datos["personas"]
        nueva_entrega = Entrega(
            usuario_que_entrega=usuario_que_entrega,
            id_tipo_comida=datos["id_tipo_comida"],
            id_responsable=datos.get("id_responsable"),
            responsable_dni=datos.get("responsable_dni"),
            responsable_nombre=datos.get("responsable_nombre"),
            responsable_apellido=datos.get("responsable_apellido"),
        )

        db.session.add(nueva_entrega)
        db.session.flush()    # asigna nueva_entrega.id

        errores = []
        afectadas = []
        for persona_id in personas:
            solicitud = ServicioSolicitud.obtener_solicitud_filtrada(persona_id, datos)
            # marca la solicitud como entregada solo si sigue sin entregar.
            # Verificar y marcar en un unico UPDATE evita que dos pedidos simultaneos
            # registren la misma comida: el segundo modifica 0 filas.
            resultado = db.session.execute(
                update(Solicitud)
                .where(Solicitud.id == solicitud.id, Solicitud.id_entrega.is_(None))
                .values(id_entrega=nueva_entrega.id)
            )

            if resultado.rowcount == 0:
                mensaje = f"error: la persona {solicitud.personal.dni} ya retiró su comida para {solicitud.tipo_comida.tipo}. "
                errores.append(mensaje)
                afectadas.append({"person_id": persona_id, "mensaje": mensaje.strip()})

        if(len(errores) > 0):
            db.session.rollback()    # descarta la entrega y todo lo agregado en este pedido
            error = Conflict(errores)
            error.personas_afectadas = afectadas    # la API las informa una por una
            raise error
        db.session.commit()  
        return nueva_entrega
    



    def obtener_resumen(fecha, tipo_comida_id, id_sector) -> dict:
        """
        Calcula el resumen entre comidas autorizadas y entregadas.

        Cuenta las solicitudes nominadas autorizadas y las personas que
        retiraron su comida, separadas por tipo de comida y tipo de menú.
        Los filtros son opcionales y se aplican sobre ambas consultas.

        Args:
            fecha (date | None): Fecha a consultar (fecha de retiro para las
                autorizadas y fecha de creación para las entregadas).
            tipo_comida_id (int | None): ID del tipo de comida.
            id_sector (int | None): ID del sector.

        Returns:
            dict: Diccionario con la fecha consultada, el resumen por tipo de
            comida y menú, y los totales de comidas autorizadas y entregadas.
        """

        cond_solicitud = [Solicitud.borrado_logico == False]
        cond_entrega = []
        if fecha is not None:
            cond_solicitud.append(Solicitud.fecha_para_retiro == fecha)
            cond_entrega.append(cast(Entrega.created_at, Date) == fecha)
        if tipo_comida_id is not None:
            cond_solicitud.append(Solicitud.id_tipo_comida == tipo_comida_id)
            cond_entrega.append(Solicitud.id_tipo_comida == tipo_comida_id)
        if id_sector is not None:
            cond_solicitud.append(Solicitud.id_sector == id_sector)
            cond_entrega.append(Solicitud.id_sector == id_sector)

        # AUTORIZADAS: una solicitud autorizada = una persona autorizada para esa comida.
        # GROUP BY (comida, menu) y count(*) hace que la base devuelva una fila por cada combinacion
        autorizadas = db.session.execute(
            select(Solicitud.id_tipo_comida, Solicitud.id_menu, func.count())
            .join(Solicitud.estado)
            .where(func.lower(Estado.nombre) == AUTORIZADO, *cond_solicitud)
            .group_by(Solicitud.id_tipo_comida, Solicitud.id_menu)
        ).all()

        # ENTREGADAS: se cuentan PERSONAS, no entregas (una entrega puede incluir varias personas).
        # Cada solicitud con id_entrega es una persona que retiro; de ahi salen el menu y el sector
        entregadas = db.session.execute(
            select(Solicitud.id_tipo_comida, Solicitud.id_menu, func.count())
            .join(Entrega, Solicitud.id_entrega == Entrega.id)
            .where(*cond_entrega)
            .group_by(Solicitud.id_tipo_comida, Solicitud.id_menu)
        ).all()

        # junto los dos resultados por (comida, menu): una combinacion puede estar en una consulta y no en la otra
        combinado = {}
        for comida, menu, cantidad in autorizadas:
            combinado[(comida, menu)] = {"autorizadas": cantidad, "entregadas": 0}
        for comida, menu, cantidad in entregadas:
            combinado.setdefault((comida, menu), {"autorizadas": 0, "entregadas": 0})["entregadas"] = cantidad

        # nombres para mostrar
        comidas = {c.id: c.tipo for c in ServicioTipoComida.get_all_tipos_de_comida()}
        menus = {m.id: m.name for m in db.session.scalars(select(Menu)).all()}


        resumen = [
            {
                "tipo_comida_id": comida,
                "tipo_comida": comidas.get(comida),
                "tipo_menu_id": menu,
                "tipo_menu": menus.get(menu),
                **totales,
            }
            for (comida, menu), totales in combinado.items()
        ]
        resumen.sort(key=lambda r: (r["tipo_comida_id"], r["tipo_menu_id"]))

        return {
            "fecha": fecha.isoformat() if fecha else None,
            "resumen": resumen,
            "total_autorizadas": sum(r["autorizadas"] for r in resumen),
            "total_entregadas": sum(r["entregadas"] for r in resumen),
        }
    