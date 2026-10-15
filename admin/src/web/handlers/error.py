from dataclasses import dataclass
import logging
from flask import render_template, request, session
from werkzeug.exceptions import Forbidden

logger = logging.getLogger(__name__)

@dataclass
class HTTPerror:
    code: int
    message: str
    description: str

def contexto():
    # que se pidio y quien lo pidio, para encontrar la peticion en el log
    return f"{request.method} {request.path} usuario={session.get('user_id', 'anonimo')}"

def not_found(e):
    logger.warning("404 %s", contexto())
    error = HTTPerror(
        code=404,
        message="Pagina no encontrada",
        description="Lo sentimos, la página que estás buscando no existe."
    )
    return render_template('error.html', error=error), 404
def unauthorized(e):
    logger.warning("401 %s", contexto())
    error = HTTPerror(
        code=401,
        message="No autorizado",
        description="No tienes permiso para acceder a esta página."
    )
    return render_template('error.html', error=error), 401
def forbidden(e):
    logger.warning("403 %s motivo=%s", contexto(), e.description)
    descripcion = e.description if e.description != Forbidden.description else "No tienes permiso para acceder a esta página."
    error = HTTPerror(
        code=403,
        message="Acceso denegado",
        description=descripcion
    )
    return render_template('error.html', error=error), 403
def internal_server_error(e):
    # el traceback ya lo registra Flask justo antes de llamar a este manejador; aca se suma quien hizo la peticion
    logger.error("500 %s", contexto())
    error = HTTPerror(
        code=500,
        message="Error interno del servidor",
        description="Ha ocurrido un error en el servidor. Por favor, inténtalo de nuevo más tarde."
    )
    return render_template('error.html', error=error), 500