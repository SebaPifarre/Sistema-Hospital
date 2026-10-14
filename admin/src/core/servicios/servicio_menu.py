from src.core.database import db
from src.core.modelos.comida_menu_related.menus import Menu
from sqlalchemy import select

class ServicioMenu:
    def get_all_menus():
        return db.session.scalars(select(Menu).where(Menu.borrado_logico == False)).all()