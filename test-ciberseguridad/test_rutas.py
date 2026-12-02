"""Reglas de `urls.py` (`AGENTS.md`, apartado 8.3) comprobadas sobre la tabla real."""
from django.urls import URLPattern, URLResolver, get_resolver


def recorrer(patrones, espacio=""):
    for patron in patrones:
        if isinstance(patron, URLResolver):
            yield from recorrer(patron.url_patterns, patron.namespace or espacio)
        elif isinstance(patron, URLPattern):
            yield espacio, patron


def rutas_propias():
    return [(e, p) for e, p in recorrer(get_resolver().url_patterns) if e in {"cuentas", "mapas", "resenas"}]


def test_toda_ruta_propia_tiene_nombre_y_espacio():
    assert rutas_propias()
    assert all(espacio and patron.name for espacio, patron in rutas_propias())


def test_sin_convertidores_permisivos():
    texto = " ".join(str(p.pattern) for _, p in rutas_propias())
    assert "<str:" not in texto and "<path:" not in texto


def test_sin_rutas_de_desarrollo():
    texto = " ".join(str(p.pattern) for _, p in recorrer(get_resolver().url_patterns))
    assert "__debug__" not in texto
