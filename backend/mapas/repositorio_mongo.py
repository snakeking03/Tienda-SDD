"""Único punto de acceso a MongoDB.

Colecciones:
1. `contorno_espana`: polígonos de la península, Baleares, Canarias, Ceuta y Melilla.
2. `edificios`: polígonos detectados por DeepLab, con su centroide.

Defensa contra inyección: todos los filtros se construyen aquí, con números
convertidos a `float`. Ningún operador llega desde la petición del usuario.
"""
from functools import lru_cache

from bson import ObjectId
from bson.errors import InvalidId
from django.conf import settings
from pymongo import GEOSPHERE, MongoClient


@lru_cache(maxsize=1)
def _base():
    cliente = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=3000, connectTimeoutMS=3000)
    return cliente[settings.MONGO_BASE]


def asegurar_indices():
    _base().contorno_espana.create_index([("geometria", GEOSPHERE)])
    _base().edificios.create_index([("centroide", GEOSPHERE)])


def _punto(latitud, longitud):
    return {"type": "Point", "coordinates": [float(longitud), float(latitud)]}


def punto_en_contorno(latitud, longitud):
    filtro = {"geometria": {"$geoIntersects": {"$geometry": _punto(latitud, longitud)}}}
    return _base().contorno_espana.find_one(filtro, projection={"_id": 1}) is not None


def edificio_cercano(latitud, longitud, distancia_maxima_metros):
    """Devuelve (id, latitud, longitud) del centroide más cercano o None."""
    filtro = {
        "centroide": {
            "$near": {"$geometry": _punto(latitud, longitud), "$maxDistance": float(distancia_maxima_metros)}
        }
    }
    edificio = _base().edificios.find_one(filtro, projection={"centroide": 1})
    if edificio is None:
        return None
    lon, lat = edificio["centroide"]["coordinates"]
    return str(edificio["_id"]), lat, lon


def poligono_edificio(edificio_id):
    try:
        clave = ObjectId(edificio_id)
    except (InvalidId, TypeError):
        return None
    edificio = _base().edificios.find_one({"_id": clave}, projection={"geometria": 1, "_id": 0})
    return edificio["geometria"] if edificio else None


def reemplazar_contorno(geometrias, fuente):
    coleccion = _base().contorno_espana
    coleccion.delete_many({})
    coleccion.insert_many([{"geometria": g, "fuente": fuente} for g in geometrias])
    asegurar_indices()


def guardar_edificios(edificios, zona):
    """`edificios` es una lista de diccionarios con `geometria` y `centroide` en GeoJSON."""
    coleccion = _base().edificios
    coleccion.delete_many({"zona": zona})
    if edificios:
        coleccion.insert_many([{**e, "zona": zona} for e in edificios])
    asegurar_indices()
