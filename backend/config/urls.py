"""Tabla de rutas.

Reglas aplicadas (`AGENTS.md`, apartado 8.3):
1. Rutas del administrador leídas del entorno.
2. Cada `include()` lleva espacio de nombres; las de terceros no se usan.
3. Rutas de desarrollo solo con `DEBUG`; hoy no hay ninguna.
"""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("api/v1/cuentas/", include(("cuentas.urls", "cuentas"))),
    path("api/v1/resenas/", include(("resenas.urls", "resenas"))),
    path("api/v1/", include(("mapas.urls", "mapas"))),
]
