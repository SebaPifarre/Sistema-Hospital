from src.core.database import db
from src.core.modelos.comida_menu_related.menus import Menu
from sqlalchemy import select

class ServicioMenu:
    def get_all_menus():
        return db.session.scalars(select(Menu).where(Menu.borrado_logico == False)).all()

    def get_menu_nombre(nombre:str)->Menu:
    # retorna el menu con ese nombre, None si no existe
        return db.session.scalars(
            select(Menu).where(Menu.name == nombre)
            ).first() 

    def get_menu_id(id_menu:int) -> Menu:
        return db.session.get(Menu,id_menu)