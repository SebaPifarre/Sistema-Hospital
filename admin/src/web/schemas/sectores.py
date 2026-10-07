from pydantic import BaseModel as Schema, ConfigDict, Field

class SectorPOST(Schema):
    model_config = ConfigDict(str_strip_whitespace=True) # Que borre los espacios en blanco
    nombre: str = Field(min_length=1, max_length=100)
    descripcion: str = Field(max_length=200)

class SectorGET(Schema):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    descripcion: str