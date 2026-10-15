from src.core.modelos import Rol, Permission, RolePermission
from src.core.database import db, commit
from sqlalchemy import select
import bcrypt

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
TIPOS_DE_COMIDA = ("Desayuno", "Almuerzo", "Merienda", "Cena")

def seed_tipos_de_comida():
    # Igual que los menus: carga los tipos de comida que falten y deja los que ya estan.
    from src.core.modelos import TipoDeComida
    for tipo in TIPOS_DE_COMIDA:
        existente = db.session.scalar(select(TipoDeComida).where(TipoDeComida.tipo == tipo))
        if existente is None:
            db.session.add(TipoDeComida(tipo=tipo))
    commit()


# Roles y usuario admin
ROLES = ("Admin", "Jefe de Servicio", "Servicio Alimentación", "Sector Comedor")

# credenciales solo para desarrollo: cambiarlas fuera de local
ADMIN = {"correo_electronico": "admin@admin.com", "contrasenia": "admin1234",
         "nombre": "Admin", "apellido": "Admin", "dni": 12345678}

def seed_roles():
    from src.core.modelos import Rol
    for nombre in ROLES:
        existente = db.session.scalar(select(Rol).where(Rol.rol == nombre))
        if existente is None:
            db.session.add(Rol(rol=nombre))
    commit()

def seed_admin():
    from src.core.modelos import Rol, Usuario
    existente = db.session.scalar(select(Usuario).where(Usuario.correo_electronico == ADMIN["correo_electronico"]))
    if existente is not None:
        return
    rol_admin = db.session.scalar(select(Rol).where(Rol.rol == "Admin"))
    hash_contrasenia = bcrypt.hashpw(ADMIN["contrasenia"].encode(), bcrypt.gensalt()).decode()
    db.session.add(Usuario(rol_id=rol_admin.id, correo_electronico=ADMIN["correo_electronico"],
                           nombre=ADMIN["nombre"], apellido=ADMIN["apellido"], dni=ADMIN["dni"],
                           contrasenia=hash_contrasenia))
    commit()

# Permisos
PERMISOS = (
    "user_index", "user_show", "user_new", "user_update", "user_destroy", "user_block",
    "sector_index", "sector_show", "sector_new", "sector_update", "sector_destroy",
    "personal_index", "personal_show", "personal_new", "personal_update", "personal_destroy",
    "cupo_index", "cupo_show", "cupo_new", "cupo_update", "cupo_destroy",
    "pedido_index", "pedido_show", "pedido_new", "pedido_update", "pedido_destroy",
    "autorizacion_index", "autorizacion_show", "autorizacion_update", "autorizacion_reject",
    "comida_index", "comida_show", "entrega_index", "entrega_show", "entrega_new",
    "resumen_pedido", "resumen_autorizacion", "resumen_entrega",
    "configuracion_show", "configuracion_update",
)

PERMISOS_POR_ROL = {
    "Servicio Alimentación": (
        "sector_index", "sector_show",
        "personal_index", "personal_show", "personal_new", "personal_update", "personal_destroy",
        "cupo_index", "cupo_show", "cupo_new", "cupo_update", "cupo_destroy",
        "autorizacion_index", "autorizacion_show", "autorizacion_update", "autorizacion_reject",
        "comida_index", "comida_show", "entrega_index", "entrega_show",
        "resumen_pedido", "resumen_autorizacion", "resumen_entrega",
    ),
    "Sector Comedor": (
        "sector_index", "sector_show",
        "personal_index", "personal_show",
        "cupo_index", "cupo_show",
        "comida_index", "comida_show", "entrega_index", "entrega_show", "entrega_new",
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
            mensaje_mantenimiento="El sitio está en mantenimiento."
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