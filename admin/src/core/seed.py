from src.core.modelos import Rol, Permission, RolePermission
from src.core.database import db, commit
from sqlalchemy import func, select
from datetime import date, datetime, time, timedelta
import bcrypt

ADMINS = [
    {"correo_electronico": "admin@admin.com", "contrasenia": "admin1234",
     "nombre": "Admin", "apellido": "Admin", "dni": 12345678},
    {"correo_electronico": "admin2@test.com", "contrasenia": "test1234",
     "nombre": "Admin", "apellido": "Segundo", "dni": 12345679},
]

SERVICIO_ALIMENTACION_PRUEBA = [
    {"correo_electronico": "alimentacion@test.com", "contrasenia": "test1234",
     "nombre": "María", "apellido": "Alimentación", "dni": 30999888},
    {"correo_electronico": "alimentacion2@test.com", "contrasenia": "test1234",
     "nombre": "Jorge", "apellido": "Ruiz", "dni": 30999777},
]

SECTOR_COMEDOR_PRUEBA = [
    {"correo_electronico": "comedor1@test.com", "contrasenia": "test1234",
     "nombre": "Rosa", "apellido": "Benítez", "dni": 30888111},
    {"correo_electronico": "comedor2@test.com", "contrasenia": "test1234",
     "nombre": "Héctor", "apellido": "Molina", "dni": 30888222},
]

JEFES_PRUEBA = [
    {"correo_electronico": "jefe1@test.com", "contrasenia": "test1234",
     "nombre": "Juan", "apellido": "Pérez", "dni": 30111222, "sector": "Laboratorio"},
    {"correo_electronico": "jefe2@test.com", "contrasenia": "test1234",
     "nombre": "María", "apellido": "Gómez", "dni": 30222333, "sector": "Laboratorio"},
    {"correo_electronico": "jefe3@test.com", "contrasenia": "test1234",
     "nombre": "Pedro", "apellido": "López", "dni": 30333444, "sector": "Quirófano"},
]


def crear_usuarios(usuarios, nombre_rol):
    """
    Crea los usuarios de la lista con el rol indicado, sin sector.

    Saltea los que ya existen (por correo), así se puede correr el seed varias veces.
    """
    from src.core.modelos import Usuario

    rol = db.session.scalar(select(Rol).where(Rol.rol == nombre_rol))
    if rol is None:
        raise ValueError(f"No existe el rol {nombre_rol}.")

    for datos in usuarios:
        existente = db.session.scalar(select(Usuario).where(Usuario.correo_electronico == datos["correo_electronico"]))
        if existente is not None:
            continue
        hash_contrasenia = bcrypt.hashpw(datos["contrasenia"].encode(), bcrypt.gensalt()).decode()
        db.session.add(Usuario(rol_id=rol.id, correo_electronico=datos["correo_electronico"],
                               nombre=datos["nombre"], apellido=datos["apellido"], dni=datos["dni"],
                               contrasenia=hash_contrasenia, sector_id=None, bloqueado=False))
    commit()


# Personal
TIPOS_PERSONAL = ("Residente", "Personal Fijo")

def seed_tipos_personal():
    from src.core.modelos import TipoPersonalHospital
    for nombre in TIPOS_PERSONAL:
        existente = db.session.scalar(select(TipoPersonalHospital).where(TipoPersonalHospital.nombre == nombre))
        if existente is None:
            db.session.add(TipoPersonalHospital(nombre=nombre))
    commit()


# Menus
MENUS = {
    "General": "Menú estándar del comedor, sin restricciones alimentarias. Incluye carnes, lácteos, harinas y verduras.",
    "Vegetariano": "Sin carnes rojas, pollo, cerdo ni pescado. Incluye huevo, lácteos, legumbres, cereales y verduras.",
    "Celíaco": "Sin TACC (trigo, avena, cebada y centeno). Elaborado con productos aptos y sin contaminación cruzada.",
}

def seed_menus():
    from src.core.modelos import Menu
    for nombre, descripcion in MENUS.items():
        existente = db.session.scalar(select(Menu).where(Menu.name == nombre))
        if existente is None:
            db.session.add(Menu(name=nombre, descripcion=descripcion))
    commit()


# Tipos de comida
TIPOS_DE_COMIDA = (
    ("Desayuno", time(7, 0), time(9, 0)),
    ("Almuerzo", time(12, 0), time(14, 0)),
    ("Merienda", time(16, 0), time(18, 0)),
    ("Cena", time(20, 0), time(22, 0))
)


def seed_tipos_de_comida():
    from src.core.modelos.configuracion.horarios_comidas import HorariosComidas
    from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida 

    for tipo, hora_inicio, hora_fin in TIPOS_DE_COMIDA:

        # Buscar el tipo de comida
        existente = db.session.scalar(
            select(TipoDeComida).where(
                TipoDeComida.tipo == tipo
            )
        )

        # Si no existe, crearlo
        if existente is None:
            existente = TipoDeComida(tipo=tipo)
            db.session.add(existente)
            db.session.flush()

        # Buscar si ya tiene un horario asociado
        horario_existente = db.session.scalar(
            select(HorariosComidas).where(
                HorariosComidas.id_comida == existente.id
            )
        )

        # Si no tiene horario, crear uno predeterminado
        if horario_existente is None:
            nuevo_horario = HorariosComidas(
                id_comida=existente.id,
                horario_inicio=hora_inicio,
                horario_fin=hora_fin
            )
            db.session.add(nuevo_horario)

    commit()


# Roles
ROLES = ("Admin", "Jefe de Servicio", "Servicio Alimentación", "Sector Comedor")

def seed_roles():
    from src.core.modelos import Rol
    for nombre in ROLES:
        existente = db.session.scalar(select(Rol).where(Rol.rol == nombre))
        if existente is None:
            db.session.add(Rol(rol=nombre))
    commit()

def seed_admin():
    crear_usuarios(ADMINS, "Admin")

PERMISOS = (
    "user_index", "user_show", "user_new", "user_update", "user_destroy", "user_block",
    "sector_index", "sector_show", "sector_new", "sector_update", "sector_destroy",
    "personal_index", "personal_show", "personal_new", "personal_update", "personal_destroy",
    "cupo_index", "cupo_show", "cupo_new", "cupo_update", "cupo_destroy",
    "pedido_index", "pedido_show", "pedido_new", "pedido_update", "pedido_destroy",
    "autorizacion_index", "autorizacion_show", "autorizacion_update", "autorizacion_reject",
    "comida_index", "comida_show", "delivery_index", "delivery_show", "delivery_new", "delivery_summary", "delivery_cancel",
    "resumen_pedido", "resumen_autorizacion", "resumen_entrega",
    "configuracion_show", "configuracion_update",
    "almuerzo_residente_new",
)

PERMISOS_POR_ROL = {
    "Servicio Alimentación": (
        "sector_index", "sector_show",
        "personal_index", "personal_show", "personal_new", "personal_update", "personal_destroy",
        "cupo_index", "cupo_show", "cupo_new", "cupo_update", "cupo_destroy",
        "autorizacion_index", "autorizacion_show", "autorizacion_update", "autorizacion_reject",
        "comida_index", "comida_show", "delivery_index", "delivery_show", "delivery_summary",
        "resumen_pedido", "resumen_autorizacion", "resumen_entrega",
        "almuerzo_residente_new",
    ),
    "Sector Comedor": (
        "sector_index", "sector_show",
        "personal_index", "personal_show",
        "cupo_index", "cupo_show",
        "comida_index", "comida_show", "delivery_index", "delivery_show", "delivery_new", "delivery_summary", "delivery_cancel",
    ),
    "Jefe de Servicio": (
        "personal_index", "personal_show", "personal_new", "personal_update", "personal_destroy",
        "cupo_index", "cupo_show",
        "pedido_index", "pedido_show", "pedido_new", "pedido_update", "pedido_destroy",
        "resumen_pedido",
    ),
}

def seed_permisos():
    from src.core.modelos import Permission
    for nombre in PERMISOS:
        existente = db.session.scalar(select(Permission).where(Permission.rol == nombre))
        if existente is None:
            db.session.add(Permission(rol=nombre))
    commit()

def seed_permisos_admin():
    # el admin tiene todos los permisos que existan
    rol_admin = db.session.scalar(select(Rol).where(Rol.rol == "Admin"))
    for permiso in db.session.scalars(select(Permission)).all():
        existente = db.session.scalar(select(RolePermission).where(
            RolePermission.role_id == rol_admin.id, RolePermission.permission_id == permiso.id))
        if existente is None:
            db.session.add(RolePermission(role_id=rol_admin.id, permission_id=permiso.id))
    commit()

def seed_permisos_roles():
    for nombre_rol, permisos in PERMISOS_POR_ROL.items():
        rol_actual = db.session.scalar(select(Rol).where(nombre_rol == Rol.rol))
        for p in permisos:
            permiso = db.session.scalar(select(Permission).where(Permission.rol == p))
            ya_existia = db.session.scalar(select(RolePermission).where(RolePermission.role_id == rol_actual.id, RolePermission.permission_id == permiso.id))
            if (ya_existia is None):
                db.session.add(RolePermission(role_id=rol_actual.id, permission_id=permiso.id))
    commit()

def seed_Configuracion():
    from src.core.modelos.configuracion.mantenimiento import Mantenimiento
    from src.core.modelos.configuracion.paginacion import Paginacion
    existe= db.session.scalar(select(Mantenimiento).where(Mantenimiento.id==1))
    if not existe:
        nuevo_mantenimiento = Mantenimiento(
            mantenimiento_activo=False, 
            mensaje_mantenimiento="El sitio está en mantenimiento.",
            horario_corte_pedido="20:00"
        )
        db.session.add(nuevo_mantenimiento)
    existe= db.session.scalar(select(Paginacion).where(Paginacion.id==1))
    if not existe: 
        nueva_paginacion = Paginacion(elementos_por_pagina=25)
        db.session.add(nueva_paginacion)
    commit()

PERIODICIDAD= ("diaria", "semanal", "mensual")
def seed_Periodicidad():
     from src.core.modelos.servicios_related.perioricidad import Periodicidad
     for tipo in PERIODICIDAD:
            existente = db.session.scalar(select(Periodicidad).where(Periodicidad.nombre == tipo))
            if existente is None:
                db.session.add(Periodicidad(nombre=tipo))
     commit()

ESTADOS= ("confirmado", "autorizado", "rechazado")
def seed_Estado():
    from src.core.modelos.servicios_related.estados import Estado 
    for estado in ESTADOS:
        existente = db.session.scalar(select(Estado).where(Estado.nombre== estado))
        if existente is None:
            db.session.add(Estado(nombre=estado))
    commit()


# Periodicidades
PERIODICIDADES = ("diaria", "semanal", "mensual")

def seed_periodicidades():
    from src.core.modelos import Periodicidad

    for nombre in PERIODICIDADES:
        existente = db.session.scalar(
            select(Periodicidad).where(Periodicidad.nombre == nombre)
        )

        if existente is None:
            db.session.add(Periodicidad(nombre=nombre))

    commit()



# Tipos de solicitud
TIPOS_SOLICITUD = ("Regular", "Excepcion", "Residente")

def seed_tipos_solicitud():
    from src.core.modelos import TipoSolicitud

    for nombre in TIPOS_SOLICITUD:
        existente = db.session.scalar(
            select(TipoSolicitud).where(TipoSolicitud.nombre == nombre)
        )

        if existente is None:
            db.session.add(TipoSolicitud(nombre=nombre))

    commit()

# Sectores
SECTORES_PRUEBA = {
    "Laboratorio": {
        "descripcion": "Sector de laboratorio para pruebas de la API.",
        "activo": True
    },
    "Quirófano": {
        "descripcion": "Sector quirúrgico para pruebas de la API.",
        "activo": True
    },
    "Mantenimiento": {
        "descripcion": "Sector inactivo para pruebas de la API.",
        "activo": False
    },
    "Pediatría": {
        "descripcion": "Sector de pediatría para pruebas de la API.",
        "activo": True
    }
}

SECTOR_RESIDENTES = {
    "Residentes": {
        "descripcion": "Almuerzos de los residentes generados por el Servicio de Alimentación. No tiene Jefes de Servicio ni cupos; no consume cupos de otros sectores.",
        "activo": True,
        "es_residentes": True
    }
}


def seed_sector_residentes():
    from src.core.modelos import Sector
    
    for nombre, datos in SECTOR_RESIDENTES.items():
        existente = db.session.scalar(
            select(Sector).where(Sector.nombre == nombre)
        )

        if existente is None:
            db.session.add(
                Sector(
                    nombre=nombre,
                    descripcion=datos["descripcion"],
                    activo=datos["activo"],
                    es_residentes=datos["es_residentes"],
                )
            )

    commit()

def seed_sectores_prueba():
    """Carga los sectores necesarios para probar la API de pedidos."""

    from src.core.modelos import Sector

    for nombre, datos in SECTORES_PRUEBA.items():

        existente = db.session.scalar(
            select(Sector).where(Sector.nombre == nombre)
        )

        if existente is None:
            db.session.add(
                Sector(
                    nombre=nombre,
                    descripcion=datos["descripcion"],
                    activo=datos["activo"]
                )
            )

    commit()


# Jefes de servicio (los datos están en JEFES_PRUEBA, arriba de todo)

def seed_jefes_servicio():
    """Carga usuarios Jefe de Servicio asociados a sectores de prueba."""

    from src.core.modelos import Usuario, Rol, Sector

    # Agarro el rol.
    rol_jefe = db.session.scalar(
        select(Rol).where(Rol.rol == "Jefe de Servicio")
    )

    if rol_jefe is None:
        raise ValueError("No existe el rol Jefe de Servicio.")

    for datos in JEFES_PRUEBA:
        # Para cada jefe: 
        # Verificamos que no exista otro usuario con ese correo.
        # Recuperamos el sector correspondiente.    
        # Hasheamos su contraseña con bcrypt.
        # Creamos el usuario con el rol y sector correctos.

        existente = db.session.scalar(
            select(Usuario).where(
                Usuario.correo_electronico == datos["correo_electronico"]
            )
        )

        if existente is not None:
            continue

        sector = db.session.scalar(
            select(Sector).where(
                Sector.nombre == datos["sector"]
            )
        )

        if sector is None:
            raise ValueError(
                f"No existe el sector {datos['sector']}"
            )

        hash_contrasenia = bcrypt.hashpw(
            datos["contrasenia"].encode(),
            bcrypt.gensalt()
        ).decode()

        usuario = Usuario(
            rol_id=rol_jefe.id,
            correo_electronico=datos["correo_electronico"],
            nombre=datos["nombre"],
            apellido=datos["apellido"],
            dni=datos["dni"],
            contrasenia=hash_contrasenia,
            sector_id=sector.id,
            bloqueado=False
        )

        db.session.add(usuario)

    commit()


# Personal de prueba
PERSONAL_PRUEBA = [
    {
        "dni": 40111222,
        "nombre": "Ana",
        "apellido": "Martínez",
        "tipo": "Personal Fijo",
        "sector": "Laboratorio",
        "menu": "General",
        "activo": True
    },
    {
        "dni": 40222333,
        "nombre": "Lucía",
        "apellido": "Fernández",
        "tipo": "Personal Fijo",
        "sector": "Laboratorio",
        "menu": "Vegetariano",
        "activo": True
    },
    {
        "dni": 40333444,
        "nombre": "Carlos",
        "apellido": "Rodríguez",
        "tipo": "Personal Fijo",
        "sector": "Laboratorio",
        "menu": "Celíaco",
        "activo": True
    },
    {
        "dni": 40444555,
        "nombre": "Sofía",
        "apellido": "Torres",
        "tipo": "Personal Fijo",
        "sector": "Laboratorio",
        "menu": "General",
        "activo": True
    },
    {
        "dni": 40555666,
        "nombre": "Martín",
        "apellido": "Díaz",
        "tipo": "Personal Fijo",
        "sector": "Laboratorio",
        "menu": "General",
        "activo": False
    },
    {
        "dni": 40666777,
        "nombre": "Laura",
        "apellido": "Romero",
        "tipo": "Personal Fijo",
        "sector": "Quirófano",
        "menu": "General",
        "activo": True
    },
    {
        "dni": 40777888,
        "nombre": "Pablo",
        "apellido": "Sánchez",
        "tipo": "Residente",
        "sector": None,
        "menu": "Vegetariano",
        "activo": True
    },
    {
        "dni": 40888999,
        "nombre": "Valentina",
        "apellido": "Castro",
        "tipo": "Residente",
        "sector": None,
        "menu": "General",
        "activo": False
    }, 
    {
        "dni": 41888000,
        "nombre": "Julieta",
        "apellido": "Cruz",
        "tipo": "Residente",
        "sector": None,
        "menu": "General",
        "activo": True
    }
]


def seed_personal_pruebas():
    """Carga personal activo, inactivo y residentes para probar pedidos."""

    from src.core.modelos import (
        Personal,
        TipoPersonalHospital,
        Sector,
        Menu
    )

    for datos in PERSONAL_PRUEBA:

        existente = db.session.scalar(
            select(Personal).where(
                Personal.dni == datos["dni"]
            )
        )

        if existente is not None:
            continue

        tipo_personal = db.session.scalar(
            select(TipoPersonalHospital).where(
                TipoPersonalHospital.nombre == datos["tipo"]
            )
        )

        if tipo_personal is None:
            raise ValueError(
                f"No existe el tipo de personal {datos['tipo']}"
            )

        menu = db.session.scalar(
            select(Menu).where(
                Menu.name == datos["menu"]
            )
        )

        if menu is None:
            raise ValueError(
                f"No existe el menú {datos['menu']}"
            )

        sector_id = None

        if datos["sector"] is not None:

            sector = db.session.scalar(
                select(Sector).where(
                    Sector.nombre == datos["sector"]
                )
            )

            if sector is None:
                raise ValueError(
                    f"No existe el sector {datos['sector']}"
                )

            sector_id = sector.id

        persona = Personal(
            dni=datos["dni"],
            nombre=datos["nombre"],
            apellido=datos["apellido"],
            id_tipo_personal=tipo_personal.id,
            sector_id=sector_id,
            menu_id=menu.id,
            activo=datos["activo"]
        )

        db.session.add(persona)

    commit()


# Cupos de prueba
CUPOS_PRUEBA = {
    "Laboratorio": {
        "Desayuno": 2,
        "Almuerzo": 3,
        "Merienda": 2,
        "Cena": 2
    },
    "Quirófano": {
        "Desayuno": 3,
        "Almuerzo": 3,
        "Merienda": 3,
        "Cena": 3
    },
    "Pediatría": {
            "Desayuno": 3,
            "Almuerzo": 3,
            "Merienda": 3,
            "Cena": 3
        }
}


def seed_cupos_pruebas():
    """Configura los cupos de comida de los sectores de prueba."""

    from src.core.modelos import Cupo, Sector, TipoDeComida

    for nombre_sector, comidas in CUPOS_PRUEBA.items():

        sector = db.session.scalar(
            select(Sector).where(
                Sector.nombre == nombre_sector
            )
        )

        if sector is None:
            raise ValueError(
                f"No existe el sector {nombre_sector}"
            )

        if not sector.activo:
            raise ValueError(
                f"No se pueden crear cupos para el sector inactivo {nombre_sector}"
            )

        for nombre_comida, cantidad in comidas.items():

            tipo_comida = db.session.scalar(
                select(TipoDeComida).where(
                    TipoDeComida.tipo == nombre_comida
                )
            )

            if tipo_comida is None:
                raise ValueError(
                    f"No existe el tipo de comida {nombre_comida}"
                )

            existente = db.session.scalar(
                select(Cupo).where(
                    Cupo.id_sector == sector.id,
                    Cupo.id_tipo_comida == tipo_comida.id
                )
            )

            if existente is None:

                cupo = Cupo(
                    id_sector=sector.id,
                    id_tipo_comida=tipo_comida.id,
                    cantidad_de_comensales=cantidad
                )

                db.session.add(cupo)

    commit()


# Usuarios del Servicio de Alimentación y del Sector Comedor (los datos están arriba de todo)
def seed_usuario_servicio_alimentacion():
    crear_usuarios(SERVICIO_ALIMENTACION_PRUEBA, "Servicio Alimentación")


def seed_usuarios_sector_comedor():
    crear_usuarios(SECTOR_COMEDOR_PRUEBA, "Sector Comedor")


def seed_solicitudes_y_entregas_prueba():
    """Carga pedidos de ejemplo confirmados, autorizados, rechazados y entregados.

    Se generan pedidos para los cinco días más recientes: uno rechazado, uno
    confirmado y tres autorizados. La función puede
    ejecutarse repetidamente: si ya existe un pedido para el sector y fecha,
    conserva los datos existentes y no vuelve a insertar ese grupo de prueba.
    """
    from src.core.modelos import (
        Cupo,
        Entrega,
        Estado,
        HistorialAutorizacion,
        Pedido,
        Periodicidad,
        Personal,
        Sector,
        Solicitud,
        TipoDeComida,
        TipoSolicitud,
        Usuario,
    )

    sectores = {
        nombre: db.session.scalar(select(Sector).where(Sector.nombre == nombre))
        for nombre in ("Laboratorio", "Quirófano")
    }
    personal_por_dni = {
        dni: db.session.scalar(select(Personal).where(Personal.dni == dni))
        for dni in (40111222, 40222333, 40333444, 40444555, 40666777)
    }
    comidas = {
        nombre: db.session.scalar(select(TipoDeComida).where(TipoDeComida.tipo == nombre))
        for nombre in ("Desayuno", "Almuerzo")
    }
    estados = {
        nombre: db.session.scalar(
            select(Estado)
            .where(func.lower(Estado.nombre) == nombre)
            .order_by(Estado.id)
            .limit(1)
        )
        for nombre in ("confirmado", "autorizado", "rechazado")
    }
    tipos_solicitud = {
        nombre.casefold(): db.session.scalar(
            select(TipoSolicitud).where(func.lower(TipoSolicitud.nombre) == nombre.casefold())
        )
        for nombre in ("Regular", "Excepcion")
    }
    periodicidad = db.session.scalar(
        select(Periodicidad).where(Periodicidad.nombre == "diaria")
    )
    usuario_alimentacion = db.session.scalar(
        select(Usuario).where(Usuario.correo_electronico == "alimentacion@test.com")
    )
    usuario_comedor = db.session.scalar(
        select(Usuario).where(Usuario.correo_electronico == "comedor1@test.com")
    )

    faltantes = [
        nombre
        for nombre, registro in (
            *sectores.items(),
            *personal_por_dni.items(),
            *comidas.items(),
            *estados.items(),
            *tipos_solicitud.items(),
            ("periodicidad diaria", periodicidad),
            ("usuario de Servicio Alimentación", usuario_alimentacion),
            ("usuario de Sector Comedor", usuario_comedor),
        )
        if registro is None
    ]
    if faltantes:
        raise ValueError(f"No se pueden cargar las solicitudes de prueba; faltan datos seed: {faltantes}")

    dni_por_sector = {
        "Laboratorio": (40111222, 40222333, 40333444, 40444555),
        "Quirófano": (40666777,),
    }
    comidas_por_sector = {
        "Laboratorio": ("Desayuno", "Almuerzo"),
        "Quirófano": ("Almuerzo",),
    }
    solicitudes_hoy = {}

    for dias_atras in range(4, -1, -1):
        fecha_retiro = date.today() - timedelta(days=dias_atras)
        fecha_inicio = datetime.combine(fecha_retiro, time.min)
        nombre_estado = "rechazado" if dias_atras == 4 else "confirmado" if dias_atras == 3 else "autorizado"
        estado_pedido = estados[nombre_estado]

        for nombre_sector, sector in sectores.items():
            pedido_existente = db.session.scalar(
                select(Pedido.id).where(
                    Pedido.id_sector == sector.id,
                    Pedido.fecha_inicio == fecha_inicio,
                    Pedido.borrado_logico.is_(False),
                )
            )
            if pedido_existente is not None:
                continue

            ids_personal = [personal_por_dni[dni].id for dni in dni_por_sector[nombre_sector]]
            ids_comida = [comidas[nombre].id for nombre in comidas_por_sector[nombre_sector]]
            solicitud_existente = db.session.scalar(
                select(Solicitud.id).where(
                    Solicitud.id_sector == sector.id,
                    Solicitud.id_personal.in_(ids_personal),
                    Solicitud.id_tipo_comida.in_(ids_comida),
                    Solicitud.fecha_para_retiro == fecha_inicio,
                    Solicitud.borrado_logico.is_(False),
                ).limit(1)
            )
            if solicitud_existente is not None:
                # Puede haber un pedido real que cubra esta fecha aunque haya
                # empezado antes; no insertar solicitudes duplicadas.
                continue

            pedido = Pedido(
                id_periodicidad=periodicidad.id,
                id_sector=sector.id,
                id_estado=estado_pedido.id,
                fecha_inicio=fecha_inicio,
                fecha_fin=fecha_inicio,
                motivo_rechazo=(
                    "Pedido de prueba rechazado para validar los reportes."
                    if nombre_estado == "rechazado"
                    else None
                ),
                borrado_logico=False,
            )
            db.session.add(pedido)
            db.session.flush()

            orden = 1
            for nombre_comida in comidas_por_sector[nombre_sector]:
                comida = comidas[nombre_comida]
                personas = [personal_por_dni[dni] for dni in dni_por_sector[nombre_sector]]
                cupo = db.session.scalar(
                    select(Cupo.cantidad_de_comensales).where(
                        Cupo.id_sector == sector.id,
                        Cupo.id_tipo_comida == comida.id,
                    )
                ) or 0

                for indice, persona in enumerate(personas):
                    solicitud = Solicitud(
                        orden=orden,
                        id_sector=sector.id,
                        id_personal=persona.id,
                        id_pedido=pedido.id,
                        id_tipo_comida=comida.id,
                        id_menu=persona.menu_id,
                        id_estado=estado_pedido.id,
                        id_tipo_solicitud=tipos_solicitud["regular" if indice < cupo else "excepcion"].id,
                        fecha_para_retiro=fecha_inicio,
                        borrado_logico=False,
                    )
                    db.session.add(solicitud)
                    db.session.flush()
                    orden += 1

                    if nombre_estado != "confirmado":
                        db.session.add(
                            HistorialAutorizacion(
                                id_solicitud=solicitud.id,
                                id_usuario=usuario_alimentacion.id,
                                id_estado_anterior=estados["confirmado"].id,
                                id_estado_nuevo=estado_pedido.id,
                            )
                        )

                    if dias_atras == 0 and nombre_sector == "Laboratorio" and nombre_comida == "Desayuno":
                        solicitudes_hoy[persona.dni] = solicitud

    # Una entrega incluye a dos personas que tienen desayuno autorizado hoy.
    if all(dni in solicitudes_hoy for dni in (40111222, 40222333)):
        ids_solicitudes_entregadas = [
            solicitudes_hoy[40111222].id,
            solicitudes_hoy[40222333].id,
        ]
        ya_entregadas = db.session.scalar(
            select(Solicitud.id_entrega).where(Solicitud.id.in_(ids_solicitudes_entregadas)).limit(1)
        )
        if ya_entregadas is None:
            entrega = Entrega(
                usuario_que_entrega=usuario_comedor.id,
                id_responsable=solicitudes_hoy[40111222].id_personal,
                id_tipo_comida=comidas["Desayuno"].id,
            )
            db.session.add(entrega)
            db.session.flush()
            for solicitud_id in ids_solicitudes_entregadas:
                solicitud = db.session.get(Solicitud, solicitud_id)
                solicitud.id_entrega = entrega.id

    commit()
