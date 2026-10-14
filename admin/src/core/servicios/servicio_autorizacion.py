from collections import defaultdict
from datetime import date, timedelta
from sqlalchemy import func, select
from src.core.database import db

from werkzeug.exceptions import NotFound, Conflict, Forbidden

from sqlalchemy.exc import IntegrityError

from flask import current_app # current_app permite acceder a la app flask que está ajecutándose.

from src.core.modelos.servicios_related.pedido import Pedido
from src.core.modelos.servicios_related.estados import Estado
from src.core.modelos.servicios_related.perioricidad import Periodicidad
from src.core.modelos.servicios_related.solicitudes import Solicitud
from src.core.modelos.servicios_related.tipos_solicitud import TipoSolicitud 
from src.core.modelos.comida_menu_related.tipos_de_comida import TipoDeComida
from src.core.modelos.sector_related.sector import Sector
from src.core.modelos.sector_related.cupos import Cupo
from src.core.modelos.personal_hospital_related.personales import Personal
from src.core.modelos.usuario_related.usuarios import Usuario


class ServicioAutorizacion: 
    pass
