
from marshmallow import Schema, fields, validate

class UsuarioSchema(Schema):
    
    correo_electronico = fields.Str(required=True, validate=validate.Email())
    nombre = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    apellido = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    dni = fields.Str(required=True)
    activo = fields.Boolean(load_default=True)
    rol = fields.Method("get_rol_nombre")
    
    
    sector = fields.Method("get_sector_nombre")

    def get_rol_nombre(self, obj):    #usa obj como instancia de usuario y busca el nombre del rol y del sector
        return obj.rol_id.rol if obj.rol_id else None

    def get_sector_nombre(self, obj):
        return obj.sector_id.nombre if obj.sector_id else None
    
