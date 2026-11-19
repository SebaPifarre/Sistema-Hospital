"""Carga solicitudes de prueba para HOY en la base temporal y escribe los ids en un JSON
que usa la coleccion de Postman (environment de Newman)."""
import json
import sys
from datetime import date, datetime
from sqlalchemy import select

from src.web import create_app
from src.core.database import db
from src.core.modelos import (Personal, Sector, Menu, TipoDeComida, Estado,
                              TipoSolicitud, Pedido, Solicitud)
from src.core.modelos.servicios_related.perioricidad import Periodicidad

salida = sys.argv[1]
app = create_app()
with app.app_context():
    s = db.session
    # el seed ya deja solicitudes y entregas de hoy: se limpian para que los totales de las pruebas sean exactos
    from sqlalchemy import update, delete
    from src.core.modelos.servicios_related.entregas import Entrega
    s.execute(update(Solicitud).values(id_entrega=None))
    s.execute(delete(Entrega))
    s.execute(update(Solicitud).where(Solicitud.fecha_para_retiro >= datetime.combine(date.today(), datetime.min.time())).values(borrado_logico=True))
    s.commit()
    sector = s.scalar(select(Sector).where(Sector.nombre == "Laboratorio"))
    estados = {e.nombre.capitalize(): e for e in s.scalars(select(Estado))}
    menus = {m.name: m for m in s.scalars(select(Menu))}
    comidas = {c.tipo: c for c in s.scalars(select(TipoDeComida))}
    regular = s.scalar(select(TipoSolicitud).where(TipoSolicitud.nombre == "Regular"))
    periodicidad = s.scalars(select(Periodicidad)).first()
    # agrego personal de prueba en Laboratorio para tener 7 personas
    from src.core.modelos import TipoPersonalHospital
    fijo = s.scalar(select(TipoPersonalHospital).where(TipoPersonalHospital.nombre == "Personal Fijo"))
    for dni, nombre in ((49000001, "Prueba Uno"), (9000002, "Prueba Dos")):   # el 2do con DNI de 7 digitos
        if s.scalar(select(Personal).where(Personal.dni == dni)) is None:
            s.add(Personal(dni=dni, nombre=nombre.split()[0], apellido=nombre.split()[1],
                           id_tipo_personal=fijo.id, sector_id=sector.id,
                           menu_id=menus["General"].id, activo=True))
    s.flush()

    # primero las de Laboratorio, despues las de otros sectores activos
    personal = s.scalars(select(Personal).join(Sector, Personal.sector_id == Sector.id)
                         .where(Personal.borrado_logico == False, Personal.activo == True,
                                Sector.activo == True)
                         .order_by(Personal.sector_id != sector.id, Personal.id)).all()
    if len(personal) < 7:
        raise SystemExit(f"Hacen falta 7 personas, hay {len(personal)}")

    hoy = datetime.combine(date.today(), datetime.min.time())
    pedidos = {}
    contador = [0]

    def pedido_de(id_sector):
        if id_sector not in pedidos:
            ped = s.scalar(select(Pedido).where(Pedido.id_sector == id_sector, Pedido.fecha_inicio == hoy))
            if ped is None:
                ped = Pedido(id_periodicidad=periodicidad.id, fecha_inicio=hoy, id_sector=id_sector,
                             id_estado=estados["Autorizado"].id)
                s.add(ped)
                s.flush()
            pedidos[id_sector] = ped
        return pedidos[id_sector]

    def solicitud(p, comida, menu, estado):
        pedido = pedido_de(p.sector_id)
        contador[0] += 1
        sol = Solicitud(orden=contador[0], id_sector=p.sector_id, id_personal=p.id, id_pedido=pedido.id,
                        id_tipo_comida=comidas[comida].id, id_menu=menus[menu].id,
                        id_estado=estados[estado].id, id_tipo_solicitud=regular.id,
                        fecha_para_retiro=hoy)
        s.add(sol)
        return sol

    p = personal
    # Almuerzo
    solicitud(p[0], "Almuerzo", "General", "Autorizado")      # entrega grupal (responsable personal)
    solicitud(p[1], "Almuerzo", "Vegetariano", "Autorizado")  # entrega grupal
    solicitud(p[2], "Almuerzo", "Celíaco", "Autorizado")      # entrega individual sin responsable
    solicitud(p[3], "Almuerzo", "General", "Rechazado")       # 400: no autorizada
    solicitud(p[4], "Almuerzo", "Vegetariano", "Autorizado")  # entrega con tercero
    solicitud(p[5], "Almuerzo", "Celíaco", "Autorizado")      # concurrencia
    # p[6] no tiene solicitud de almuerzo                     # 400: sin solicitud
    # Cena
    solicitud(p[0], "Cena", "General", "Autorizado")          # misma persona, otra comida
    solicitud(p[6], "Cena", "General", "Confirmado")          # pendiente: no autorizada
    s.commit()

    ids = {
        "sector_id": sector.id,
        "almuerzo_id": comidas["Almuerzo"].id,
        "cena_id": comidas["Cena"].id,
        "desayuno_id": comidas["Desayuno"].id,
        "menu_general": menus["General"].id,
        "menu_vegetariano": menus["Vegetariano"].id,
        "menu_celiaco": menus["Celíaco"].id,
    }
    for i, persona in enumerate(p[:7]):
        ids[f"p{i}_id"] = persona.id
        ids[f"p{i}_dni"] = str(persona.dni)
        ids[f"p{i}_sector"] = persona.sector_id
    env = {"name": "entregas-test",
           "values": [{"key": k, "value": str(v), "enabled": True} for k, v in ids.items()]
                     + [{"key": "base_url", "value": "http://127.0.0.1:5055", "enabled": True}]}
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(env, f, ensure_ascii=False, indent=2)
    print(json.dumps(ids, ensure_ascii=False))
