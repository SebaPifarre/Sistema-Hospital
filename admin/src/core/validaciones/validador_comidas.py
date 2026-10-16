from src.core.servicios.consultas_comidas_service import ComidasService
from src.core.servicios.servicio_personal import ServicioPersonal

def validar_id(person_id):
    """
    Valida la existencia de un registro de personal en el sistema a partir de su identificador.

    Consulta el servicio de personal utilizando el ID provisto. En caso de no encontrar 
    ningún registro asociado, interrumpe la ejecución lanzando una excepción.

    Args:
        person_id (int): Identificador único del personal que se desea validar.

    Raises:
        ValueError: Si no se encuentra ningún registro de personal correspondiente al ID ingresado.
    """
    per= ServicioPersonal.get_personal_by_id(person_id)
    if not per:
        raise ValueError("No existe el personal ingresado")


    