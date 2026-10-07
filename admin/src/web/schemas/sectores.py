from pydantic import BaseModel as Schema, ConfigDict

class SectorPOST(Schema):
    model_config = ConfigDict(str_strip_whitespace=True) # Que borre los espacios en blanco
    nombre: str
    descripcion: str

class SectorGET(Schema):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    descripcion: str