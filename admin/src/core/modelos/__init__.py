# Importar cada modelo acá para que quede registrado en BaseModel.metadata
from .usuario_related.roles import Rol
from .usuario_related.permissions import Permission
from .usuario_related.role_permissions import RolePermission
from .usuario_related.usuarios import Usuario
from .sector_related.sector import Sector
from .sector_related.cupos import Cupo
from .personal_hospital_related.tipos_personal_hospital import TipoPersonalHospital
from .personal_hospital_related.personales import Personal
from .comida_menu_related.menus import Menu
from .comida_menu_related.tipos_de_comida import TipoDeComida
from .servicios_related.estados import Estado
from .servicios_related.perioricidad import Periodicidad
from .servicios_related.tipos_solicitud import TipoSolicitud
from .servicios_related.entregas import Entrega
from .servicios_related.pedido import Pedido
from .servicios_related.solicitudes import Solicitud
from .servicios_related.historial_autorizaciones import HistorialAutorizacion