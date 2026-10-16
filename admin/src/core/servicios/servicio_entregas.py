from src.core.modelos.servicios_related.entregas import Entrega
from src.core.modelos.servicios_related.estados import Estado
from src.core.modelos.servicios_related.entregas_personas import EntregasPersonas
from src.core.servicios.servicio_tipo_comida import ServicioTipoComida
from src.core.servicios.servicio_solicitudes import ServicioSolicitud
from src.core.modelos.comida_menu_related.menus import Menu
from src.core.database import db
from src.core.modelos.servicios_related.solicitudes import Solicitud
from sqlalchemy import exists, select, update, func, or_, cast, Date
from datetime import date

FILTROS_PERMITIDOS = {
    'fecha': lambda v: cast(Entrega.created_at, Date) == v,
    'tipo_comida_id': lambda v: Entrega.id_tipo_comida == v,  
    'id_sector': lambda v: Entrega.id_sector == v,
    }


AUTORIZADO = "autorizado"



class servicio_entregas:
    def existe_entrega(id_entrega) -> bool:
        return db.session.get(Entrega,id_entrega) is not None

    def obtener_entrega_id(id_entrega) -> Entrega:
        # devuelve entrega con la id recibida, None si no existe
        entrega = db.session.get(Entrega, id_entrega)
        return entrega

    def obtener_entregas_paginadas(filtros:dict,pagina=1, por_pagina=25):
        # Obtiene la lista paginada de entregas del stitema, con los filtros y el orden aplicados
        # devuelve una máscara de bits por cada filtro
        condiciones = [FILTROS_PERMITIDOS[campo](valor) for campo, valor in filtros.items()
                    if valor is not None and campo in FILTROS_PERMITIDOS]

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
        entregas_paginadas = db.session.scalars(
            consulta.offset(offset).limit(por_pagina)
            ).all()
        
    # 4. Retornar la lista de entregas y el número total.
        return entregas_paginadas, total_resultados


    def registrar_entrega(datos, usuario_que_entrega) -> Entrega:
        personas = datos["personas"]
        nueva_entrega = Entrega(
            usuario_que_entrega=usuario_que_entrega,
            id_tipo_comida=datos["id_tipo_comida"],
            id_menu=datos["id_menu"],
            id_responsable=datos["id_responsable"],
            id_sector=datos["id_sector"],
        )
        db.session.add(nueva_entrega)
        db.session.flush()    # asigna nueva_entrega.id

        for persona_id in personas:
            db.session.add(EntregasPersonas(id_entrega=nueva_entrega.id, id_personal=persona_id))
            # marcar solicitud como entregada (evitar retiro repetido)
            solicitud = ServicioSolicitud.obtener_solicitud_filtrada(persona_id, datos)
            solicitud.id_entrega = nueva_entrega.id
    
        db.session.commit()  
        return nueva_entrega
    



    def obtener_resumen(fecha, tipo_comida_id, id_sector) -> dict:
        # totales autorizados vs entregados, discriminados por tipo de comida y tipo de menu

        cond_solicitud = [Solicitud.borrado_logico == False]
        cond_entrega = []
        if fecha is not None:
            cond_solicitud.append(Solicitud.fecha_para_retiro == fecha)
            cond_entrega.append(cast(Entrega.created_at, Date) == fecha)
        if tipo_comida_id is not None:
            cond_solicitud.append(Solicitud.id_tipo_comida == tipo_comida_id)
            cond_entrega.append(Entrega.id_tipo_comida == tipo_comida_id)
        if id_sector is not None:
            cond_solicitud.append(Solicitud.id_sector == id_sector)
            cond_entrega.append(Entrega.id_sector == id_sector)

        # AUTORIZADAS: una solicitud autorizada = una persona autorizada para esa comida.
        # GROUP BY (comida, menu) y count(*) hace que la base devuelva una fila por cada combinacion
        autorizadas = db.session.execute(
            select(Solicitud.id_tipo_comida, Solicitud.id_menu, func.count())
            .join(Solicitud.estado)
            .where(func.lower(Estado.nombre) == AUTORIZADO, *cond_solicitud)
            .group_by(Solicitud.id_tipo_comida, Solicitud.id_menu)
        ).all()

        # ENTREGADAS: se cuentan PERSONAS, no entregas (una entrega puede incluir varias personas),
        # por eso se une con la tabla intermedia y se cuenta sobre ella
        entregadas = db.session.execute(
            select(Entrega.id_tipo_comida, Entrega.id_menu, func.count(EntregasPersonas.id_personal))
            .join(EntregasPersonas, EntregasPersonas.id_entrega == Entrega.id)
            .where(*cond_entrega)
            .group_by(Entrega.id_tipo_comida, Entrega.id_menu)
        ).all()

        # junto los dos resultados por (comida, menu): una combinacion puede estar en una consulta y no en la otra
        combinado = {}
        for comida, menu, cantidad in autorizadas:
            combinado[(comida, menu)] = {"autorizadas": cantidad, "entregadas": 0}
        for comida, menu, cantidad in entregadas:
            combinado.setdefault((comida, menu), {"autorizadas": 0, "entregadas": 0})["entregadas"] = cantidad

        # nombres para mostrar
        comidas = {c.id: c.tipo for c in ServicioTipoComida.get_all_tipos_de_comida()}
        menus = {m.id: m.nombre for m in db.session.scalars(select(Menu)).all()}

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
    