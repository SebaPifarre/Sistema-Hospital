from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException, BadRequest

from src.core.database import db
from src.core.servicios.servicio_personal import ServicioPersonal
from src.core.validaciones import validador_csv, validador_personal
import logging

logger = logging.getLogger(__name__)


class ServicioImportacionPersonal:

    def importar_personal(filas):
        """Importa el personal de las filas de un CSV que ya paso por validador_csv.validar_csv:
        una lista de filas {columna: valor} con el formato de la plantilla.
        Devuelve {"procesados": n, "importados": n, "rechazados": [{"fila", "motivo"}]},
        donde "fila" son los datos de la fila tal como vinieron en el archivo.
        Si falla una fila se informa y se sigue con las demas."""
        catalogos = validador_personal.cargar_catalogos()    # se cargan una sola vez para todas las filas

        # los nombres del CSV (tipo, sector, menu) se pasan a ids; se comparan sin tildes ni mayusculas
        normalizar = validador_csv.normalizar
        tipos = {normalizar(t.nombre): id for id, t in catalogos["tipos"].items()}
        menus = {normalizar(m.name): id for id, m in catalogos["menus"].items()}
        sectores = {normalizar(s.nombre): id for id, s in catalogos["sectores"].items()}

        importados = 0
        rechazados = []
        for fila in filas:
            try:
                form = {
                    "dni": fila["dni"],
                    "nombre": fila["nombre"],
                    "apellido": fila["apellido"],
                    "id_tipo_personal": ServicioImportacionPersonal.buscar_id(tipos, fila["tipo"], "tipo de personal"),
                    "menu_id": ServicioImportacionPersonal.buscar_id(menus, fila["menu"], "menu"),
                    # el sector puede venir vacio (residentes), pero si viene tiene que existir
                    "sector_id": ServicioImportacionPersonal.buscar_id(sectores, fila["sector"], "sector", obligatorio=False),
                }
                datos = validador_personal.validar_persona(form, catalogos=catalogos)
                ServicioPersonal.create_personal(registrar_log=False, **datos)
                importados += 1
            except HTTPException as e:
                rechazados.append({"fila": fila, "motivo": e.description})
            except SQLAlchemyError:
                # sin el rollback la sesion queda inutilizable y fallarian todas las filas que siguen
                db.session.rollback()
                rechazados.append({"fila": fila, "motivo": "Error al guardar en la base de datos"})

        if importados:
            logger.info("Importacion de personal: %d de %d filas importadas", importados, len(filas))
        if rechazados:
            logger.warning("Importacion de personal: %d de %d filas rechazadas", len(rechazados), len(filas))
        return {"procesados": len(filas), "importados": importados, "rechazados": rechazados}

    def buscar_id(opciones, valor, descripcion, obligatorio=True):
        # devuelve el id como texto, que es como lo espera validar_persona (igual que viene de un formulario)
        if not valor:
            if obligatorio:
                raise BadRequest(f"Falta el {descripcion}")
            return ""
        id_encontrado = opciones.get(validador_csv.normalizar(valor))
        if id_encontrado is None:
            raise BadRequest(f"El {descripcion} '{valor}' no existe")
        return str(id_encontrado)
