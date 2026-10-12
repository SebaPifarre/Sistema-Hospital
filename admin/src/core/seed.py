# Personal
from src.core.database import db, commit
from sqlalchemy import select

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