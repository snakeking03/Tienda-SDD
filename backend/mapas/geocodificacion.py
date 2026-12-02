"""Geocodificación con Nominatim, limitada a España.

Condiciones de uso del servidor público: identificarse con `User-Agent`, una
petición por segundo como máximo y nada de usos masivos. Para volumen, se
apunta `NOMINATIM_URL` a una instalación propia.
"""
import logging
import threading
import time

import httpx
from django.conf import settings

registro = logging.getLogger(__name__)
_cerrojo = threading.Lock()
_ultima_peticion = 0.0
INTERVALO_MINIMO = 1.0


def _esperar_turno():
    global _ultima_peticion
    with _cerrojo:
        espera = INTERVALO_MINIMO - (time.monotonic() - _ultima_peticion)
        if espera > 0:
            time.sleep(espera)
        _ultima_peticion = time.monotonic()


def geocodificar(direccion):
    """Devuelve (latitud, longitud) o None. Nunca lanza errores de red al llamador."""
    if not direccion or len(direccion) > 250:
        return None
    _esperar_turno()
    try:
        respuesta = httpx.get(
            f"{settings.NOMINATIM_URL}/search",
            params={"q": direccion, "format": "jsonv2", "countrycodes": "es", "limit": 1},
            headers={"User-Agent": settings.IDENTIFICACION_CLIENTE},
            timeout=10,
        )
        respuesta.raise_for_status()
        resultados = respuesta.json()
        if not isinstance(resultados, list) or not resultados:
            return None
        latitud, longitud = float(resultados[0]["lat"]), float(resultados[0]["lon"])
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        registro.warning("La geocodificación falló")
        return None
    if not (-90 <= latitud <= 90 and -180 <= longitud <= 180):
        return None
    return latitud, longitud
