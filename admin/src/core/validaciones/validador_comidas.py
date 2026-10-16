from src.core.servicios.consultas_comidas_service import ComidasService
from src.core.servicios.servicio_personal import ServicioPersonal

def validar_id(person_id):
    per= ServicioPersonal.get_personal_by_id(person_id)
    if not per:
        raise ValueError("No existe el personal ingresado")


    