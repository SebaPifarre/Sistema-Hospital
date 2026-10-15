from src.core.database import db
from sqlalchemy import select, or_, func 
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.servicios_related.estados import Estado
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida

class ComidasService:
  
    def buscar_autorizadas(self, fecha, dni, nya, sector, tipo_comida, pagina:int, por_page:int ):
        query = select(Solicitud, Personal).join(Personal, Solicitud.id_personal == Personal.id).join(Estado, Solicitud.id_estado == Estado.id).join(Sector, Personal.sector_id == Sector.id).where(Estado.nombre == 'autorizado' , Solicitud.borrado_logico == False)

        if fecha:
            query = query.where(Solicitud.fecha_para_retiro == fecha)
        if dni:
            query = query.where(Personal.dni == dni)
        if nya:
            # ilike para búsqueda insensible a mayúsculas y parcial
            query = query.where(or_(Personal.nombre.ilike(f"%{nya}%"), Personal.apellido.ilike(f"%{nya}%")))
        if sector:
            query = query.where(Sector.nombre == sector)
        if tipo_comida:
            query = query.join(TipoDeComida, Solicitud.id_tipo_comida == TipoDeComida.id).where(TipoDeComida.tipo == tipo_comida)

        # Convierto la consulta en una subconsulta para contar cuántas filas devuelve en total        
        subquery = query.subquery()
        count_stmt = select(func.count()).select_from(subquery)
        total = db.session.scalar(count_stmt) or 0
        items = query.offset((pagina - 1) * por_page).limit(por_page).all()
        #  Ejecutar la consulta
        # db.session.execute devuelve tuplas (Pedido, Persona) por el select
        resultados = db.session.execute(items).all()
        return resultados, total
   
    def listar_comida_por_id_fecha(self,id, fecha):
        return db.session.scalars(select(Solicitud).join(Personal, Solicitud.id_personal == Personal.id).where(Personal.id == id and Solicitud.fecha_para_retiro == fecha and Solicitud.borrado_logico == False))
        

    

