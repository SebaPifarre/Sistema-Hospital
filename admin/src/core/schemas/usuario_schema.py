
from marshmallow import Schema, fields, validate

class UsuarioSchema(Schema):
    
    id = fields.Int(dump_only=True)
    correo_electronico = fields.Str(required=True, validate=validate.Email())
    nombre = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    apellido = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    dni = fields.Str(required=True)
    activo = fields.Boolean(load_default=True)
    role_id = fields.Int(required=True)
    sector_id = fields.Int(allow_none=True)
    
   
    contrasenia = fields.Str(load_only=True, required=True, validate=validate.Length(min=8))