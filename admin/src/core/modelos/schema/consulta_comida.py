from marshmallow import Schema, fields

class PersonaSchema(Schema):
    id = fields.Int()    # person_id
    dni = fields.Str()
    nombre = fields.Str()
    apellido = fields.Str()
    sector_id = fields.Int()

class ComidaAutorizadaSchema(Schema):
    persona = fields.Nested(PersonaSchema)
    fecha_retiro = fields.Date(attribute="Solicitud.fecha_para_retiro")
    tipo_comida = fields.Int(attribute="Solicitud.id_tipo_comida")
    estado = fields.Str()
    ya_entregada = fields.Boolean(attribute="Solicitud.id_entrega")
    sector_id = fields.Int()

# Esquemas para colecciones con paginación
class PaginatedComidasSchema(Schema):
    total_registros = fields.Int()
    pagina_actual = fields.Int()
    por_pagina = fields.Int()
    total_paginas = fields.Int()
    comidas = fields.List(fields.Nested(ComidaAutorizadaSchema))