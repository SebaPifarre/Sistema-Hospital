from marshmallow import Schema, fields, validate

class SectorSchema(Schema):
    id = fields.Int(dump_only=True)  # solo sale en las respuestas, no se acepta de entrada
    nombre = fields.Str(required=True, validate=validate.Length(min=1, max=100, error="Debe tener entre {min} y {max} caracteres"))
    descripcion = fields.Str(required=True, validate=validate.Length(max=200))

sector_schema = SectorSchema()