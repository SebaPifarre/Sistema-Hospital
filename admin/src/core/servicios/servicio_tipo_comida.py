from src.core.database import db
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from src.core.validaciones.utils import NUMERO_MAXIMO_POSTGRE
from sqlalchemy import select

class ServicioTipoComida:
    def get_all_tipos_de_comida():
        return db.session.scalars(select(TipoDeComida).where(TipoDeComida.borrado_logico == False).order_by(TipoDeComida.id)).all()

    def get_tipo_de_comida_by_id(id):
        if (id > NUMERO_MAXIMO_POSTGRE):
            return None
        tipo = db.session.get(TipoDeComida, id)
        if (tipo is None or tipo.borrado_logico == True):
            return None
        return tipo
