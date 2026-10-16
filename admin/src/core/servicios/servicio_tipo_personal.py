from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.personal_hospital_related.tipos_personal_hospital import TipoPersonalHospital
from src.core.database import db
from sqlalchemy import exists, select, update, func, or_

class servicio_tipo_personal:
    def get_tipo_nombre(nombre:str)->TipoPersonalHospital:
        # retorna el tipo de personal con ese nombre, None si no existe
        return db.session.scalars(
                select(TipoPersonalHospital).where(TipoPersonalHospital.nombre == nombre)
                ).first() 
