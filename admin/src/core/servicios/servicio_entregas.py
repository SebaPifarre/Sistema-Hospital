from src.core.modelos.servicios_related.entregas import Entrega
from src.core.modelos.servicios_related.entregas_personas import EntregasPersonas
from src.core.servicios.servicio_solicitudes import ServicioSolicitud
from src.core.servicios.servicio_tipo_comida import ServicioTipoComida
from src.core.servicios.servicio_menu import ServicioMenu
from src.core.database import db
from src.core.modelos.servicios_related.solicitudes import Solicitud
from sqlalchemy import exists, select, update, func, or_
# + los imports de Entrega, Solicitud, EstadoSolicitud, TipoMenu, entregas_personas, db y servicio_tipo_comida

FILTROS_PERMITIDOS = {
    # TODO: chequear si esta bien comparar fechas de esta manera
    'fecha': lambda v: Entrega.created_at == v,
    'tipo_comida_id': lambda v: Entrega.id_tipo_comida == v,  
    'sector_id': lambda v: Entrega.sector_id == v,
    'personal_id': lambda v: Entrega.id_personal_que_recibe == v,
    }

FILTROS_RESUMEN = {
    # TODO: chequear si esta bien comparar fechas de esta manera
    'fecha': lambda v: Entrega.created_at == v,
    'tipo_comida_id': lambda v: Entrega.id_tipo_comida == v,  
    'sector_id': lambda v: Entrega.sector_id == v,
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


    def registrar_entrega(datos, id_usuario)->Entrega:
        datos_entrega = {
            "usuario_que_entrega": id_usuario,          
            "id_tipo_comida": datos["id_tipo_comida"], 
            "id_menu": datos["id_menu"],
            "id_responsable": datos["id_responsable"],
            "id_sector": datos["id_sector"],
        }
        nueva_entrega = Entrega(**datos_entrega)
        db.session.add(nueva_entrega)
        db.session.commit()
        return nueva_entrega
    
    def agregar_personas(entrega_id, personas):
        for persona_id in personas:
            datos = {
                "id_entrega": entrega_id,
                "id_personal": persona_id,
            }
            entrega_persona = EntregasPersonas(**datos)
            db.session.add(entrega_persona)
        db.session.commit()



    def obtener_resumen(fecha, tipo_comida_id, sector_id) -> dict:
        # totales autorizados vs entregados, discriminados por tipo de comida y tipo de menu

        cond_solicitud = []
        cond_entrega = []
        if fecha is not None:
            cond_solicitud.append(Solicitud.fecha_para_retiro == fecha)
            cond_entrega.append(Entrega.fecha == fecha)
        if tipo_comida_id is not None:
            cond_solicitud.append(Solicitud.id_tipo_comida == tipo_comida_id)
            cond_entrega.append(Entrega.id_tipo_comida == tipo_comida_id)
        if sector_id is not None:
            cond_solicitud.append(Solicitud.id_sector == sector_id)
            cond_entrega.append(Entrega.sector_id == sector_id)

        # AUTORIZADAS: una solicitud autorizada = una persona autorizada para esa comida.
        # GROUP BY (comida, menu) y count(*) hace que la base devuelva una fila por cada combinacion
        autorizadas = db.session.execute(
            select(Solicitud.id_tipo_comida, Solicitud.id_tipo_menu, func.count())
            .join(Solicitud.estado)
            .where(func.lower(Solicitud.estado.nombre) == AUTORIZADO, *cond_solicitud)
            .group_by(Solicitud.id_tipo_comida, Solicitud.id_tipo_menu)
        ).all()

        # ENTREGADAS: se cuentan PERSONAS, no entregas (una entrega puede incluir varias personas),
        # por eso se une con la tabla intermedia y se cuenta sobre ella
        entregadas = db.session.execute(
            select(Entrega.id_tipo_comida, Entrega.id_tipo_menu, func.count(EntregasPersonas.id_personal))
            .join(EntregasPersonas, EntregasPersonas.id_entrega == Entrega.id)
            .where(*cond_entrega)
            .group_by(Entrega.id_tipo_comida, Entrega.id_tipo_menu)
        ).all()

        # junto los dos resultados por (comida, menu): una combinacion puede estar en una consulta y no en la otra
        combinado = {}
        for comida, menu, cantidad in autorizadas:
            combinado[(comida, menu)] = {"autorizadas": cantidad, "entregadas": 0}
        for comida, menu, cantidad in entregadas:
            combinado.setdefault((comida, menu), {"autorizadas": 0, "entregadas": 0})["entregadas"] = cantidad

        # nombres para mostrar
        comidas = {c.id: c.tipo for c in ServicioTipoComida.get_all_tipos_de_comida()}
        menus = {m.id: m.nombre for m in db.session.scalars(select(ServicioMenu)).all()}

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
    