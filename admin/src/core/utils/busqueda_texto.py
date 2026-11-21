"""Búsqueda de texto que ignora las tildes (y las mayúsculas) en consultas SQL."""

from sqlalchemy import func

# La ñ no se toca: "Muñoz" y "Munoz" son apellidos distintos.
ACENTOS = "áàâäãéèêëíìîïóòôöõúùûüÁÀÂÄÃÉÈÊËÍÌÎÏÓÒÔÖÕÚÙÛÜ"
SIN_ACENTOS = "aaaaaeeeeiiiiooooouuuuAAAAAEEEEIIIIOOOOOUUUU"


def sin_tildes(texto):
    """Devuelve el texto sin tildes ni diéresis (la ñ se conserva)."""
    return texto.translate(str.maketrans(ACENTOS, SIN_ACENTOS))


def contiene_sin_tildes(columna, texto):
    """Condición SQL: la columna contiene el texto, sin importar tildes ni mayúsculas."""
    return func.translate(columna, ACENTOS, SIN_ACENTOS).ilike(f"%{sin_tildes(texto)}%")
