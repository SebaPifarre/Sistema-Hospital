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
from .servicios_related.entregas import entregas
from .servicios_related.estados import estados
from .servicios_related.pedido import pedido
from .servicios_related.perioricidad import periodicidades
from .servicios_related.solicitudes import solicitudes
from .servicios_related.tipos_solicitud import tipos_solicitud
