"""Permisos reutilizables por todas las aplicaciones."""
from rest_framework.permissions import BasePermission

GRUPO_MODERADORES = "moderadores"


def es_moderador(usuario):
    return bool(
        usuario
        and usuario.is_authenticated
        and (usuario.is_staff or usuario.groups.filter(name=GRUPO_MODERADORES).exists())
    )


class EsModerador(BasePermission):
    """Solo personas del grupo de moderadores o del equipo de administración."""

    def has_permission(self, request, view):
        return es_moderador(request.user)
