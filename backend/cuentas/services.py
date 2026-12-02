"""Reglas de sesión.

`estado_sesion` entrega a React el token contra falsificación de peticiones en
el cuerpo de la respuesta. Así la cookie del token puede ser `HttpOnly`.
"""
import logging

from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token

from cuentas.permisos import es_moderador

registro = logging.getLogger(__name__)


def estado_sesion(request):
    usuario = request.user
    return {
        "autenticado": usuario.is_authenticated,
        "usuario": usuario.get_username() if usuario.is_authenticated else None,
        "es_moderador": es_moderador(usuario),
        "csrf": get_token(request),
    }


def iniciar_sesion(request, nombre, contrasena):
    """Devuelve True si las credenciales son válidas. Nunca dice cuál falló."""
    usuario = authenticate(request, username=nombre, password=contrasena)
    if usuario is None:
        registro.info("Inicio de sesión rechazado")
        return False
    login(request, usuario)
    return True


def cerrar_sesion(request):
    logout(request)
