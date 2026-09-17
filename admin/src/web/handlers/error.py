from dataclasses import dataclass
from flask import render_template

@dataclass
class HTTPerror:
    code: int
    message: str
    description: str

def not_found(e):
    error = HTTPerror(
        code=404,
        message="Pagina no encontrada",
        description="Lo sentimos, la página que estás buscando no existe."
    )
    return render_template('error.html', error=error), 404
def unauthorized(e):
    error = HTTPerror(
        code=401,
        message="No autorizado",
        description="No tienes permiso para acceder a esta página."
    )
    return render_template('error.html', error=error), 401
def internal_server_error(e):
    error = HTTPerror(
        code=500,
        message="Error interno del servidor",
        description="Ha ocurrido un error en el servidor. Por favor, inténtalo de nuevo más tarde."
    )
    return render_template('error.html', error=error), 500