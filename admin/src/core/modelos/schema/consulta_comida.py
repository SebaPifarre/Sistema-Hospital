from marshmallow import Schema, fields

class PersonaSchema(Schema):
    id = fields.Int()    # person_id
    dni = fields.Str()
    nombre = fields.Str()
    apellido = fields.Str()
    sector_id = fields.Int()

class ComidaAutorizadaSchema(Schema):
    # Serializa el diccionario que arma GET /authorized-meals, que ya trae estas claves.
    persona = fields.Nested(PersonaSchema)
    fecha_retiro = fields.Date()
    tipo_comida = fields.Int()
    estado = fields.Str()
    ya_entregada = fields.Boolean()
    sector_id = fields.Int()
    entregada_en = fields.Str(allow_none=True)    # momento de la entrega (solo GET /meal-requests)
    menu = fields.Dict()    # {"id", "nombre"} del menú autorizado

# Esquemas para colecciones con paginación
class PaginatedComidasSchema(Schema):
    total_registros = fields.Int()
    pagina_actual = fields.Int()
    por_pagina = fields.Int()
    total_paginas = fields.Int()
    comidas = fields.List(fields.Nested(ComidaAutorizadaSchema))