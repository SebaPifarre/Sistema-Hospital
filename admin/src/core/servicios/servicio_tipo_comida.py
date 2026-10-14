from src.core.database import db
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from sqlalchemy import select

class ServicioTipoComida:
    def get_all_tipos_de_comida():
        return db.session.scalars(select(TipoDeComida).where(TipoDeComida.borrado_logico == False).order_by(TipoDeComida.id)).all()
