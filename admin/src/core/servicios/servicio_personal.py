from src.core.modelos.personal_hospital_related.personales import Personal
from sqlalchemy import select, func, or_
from src.core.database import db

class ServicioPersonal:

    def create_personal(dni, nombre, apellido, id_tipo_personal, sector_id, menu_id):
        personal_nuevo = Personal(dni=dni, nombre=nombre, apellido=apellido, id_tipo_personal=id_tipo_personal, sector_id=sector_id, menu_id=menu_id)
        db.session.add(personal_nuevo)
        db.session.commit()
        return personal_nuevo

    def listar_personal_por_sector(sector_id):
        return db.session.scalars(select(Personal).where(Personal.sector_id == sector_id)).all()

    def get_personal_by_id(id):
        aux = db.session.get(Personal, id)
        if (aux is None):
            return None
        return aux

    def get_personal_by_dni(dni):
        aux = db.session.scalar(select(Personal).where(Personal.dni == dni))
        if (aux is None):
            return None
        return aux

    def modify_personal(id, dni, nombre, apellido, id_tipo_personal, sector_id, menu_id):
        personal_modificar = ServicioPersonal.get_personal_by_id(id)
        if personal_modificar is None:
            return None
        personal_modificar.dni = dni
        personal_modificar.nombre = nombre
        personal_modificar.apellido = apellido
        personal_modificar.id_tipo_personal = id_tipo_personal
        personal_modificar.sector_id = sector_id
        personal_modificar.menu_id = menu_id
        db.session.commit()
        return personal_modificar

    def get_tipos_personal():
        from src.core.modelos.personal_hospital_related.tipos_personal_hospital import TipoPersonalHospital
        return db.session.scalars(select(TipoPersonalHospital)).all()

    def buscar_personal(dni=None, texto=None, sector_id=None, tipo_id=None, activo=None,
                    orden="apellido", sentido="asc", pagina=1, por_pagina=25):
        query = select(Personal)

        # cada filtro solo se aplica si vino cargado (None = no filtrar)
        if dni is not None:
            if not (dni.isascii() and dni.isdigit() and len(dni) <= 8):
                return [], 0    # un DNI con letras o demasiado largo no puede coincidir con ninguno
            query = query.where(Personal.dni == int(dni))
        if texto is not None:
            query = query.where(or_(Personal.nombre.ilike(f"%{texto}%"), Personal.apellido.ilike(f"%{texto}%")))
        if sector_id is not None:
            query = query.where(Personal.sector_id == sector_id)
        if tipo_id is not None:
            query = query.where(Personal.id_tipo_personal == tipo_id)
        if activo is not None:
            query = query.where(Personal.activo == activo)

        # "apellido" ordena por apellido y desempata con nombre; el id desempata el resto para que la paginacion sea estable
        if orden == "dni":
            columnas = [Personal.dni]
        elif orden == "fecha":
            columnas = [Personal.created_at]
        else:
            columnas = [Personal.apellido, Personal.nombre]
        if sentido == "desc":
            columnas = [c.desc() for c in columnas]
        query = query.order_by(*columnas, Personal.id)

        # total de resultados antes de paginar
        total_resultados = db.session.scalar(select(func.count()).select_from(query.order_by(None).subquery()))

        # Aplicar paginación
        offset = (pagina - 1) * por_pagina
        personal_paginated = db.session.scalars(query.offset(offset).limit(por_pagina)).all()

        return personal_paginated, total_resultados

    def get_menus():
        from src.core.modelos.comida_menu_related.menus import Menu
        return db.session.scalars(select(Menu)).all()