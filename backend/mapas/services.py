"""Reglas de negocio de tiendas.

Componentes:
1. `esta_en_espana`: única comprobación de cobertura (`AGENTS.md`, apartado 10.1).
2. `crear_tienda_pendiente`: geocodifica, comprueba España, ajusta al edificio
   y calcula la confianza. La usan reportes, agente y openMercantil.
3. Moderación: solo un moderador publica, rechaza o completa coordenadas.
4. Consultas públicas: solo devuelven tiendas aprobadas.
"""
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from mapas import geocodificacion, repositorio_mongo
from mapas.models import Tienda

DISTANCIA_AJUSTE_METROS = 30
MAXIMO_TIENDAS_POR_AREA = 500

# Confianza de 0 a 100. Las de origen mercantil parten más bajas porque la
# dirección registral puede no ser la tienda.
CONFIANZA = {
    (False, False): 40,  # sin ajuste a edificio, origen usuario o agente
    (True, False): 75,  # con ajuste, origen usuario o agente
    (False, True): 15,  # sin ajuste, origen mercantil
    (True, True): 30,  # con ajuste, origen mercantil
}


class FueraDeCobertura(Exception):
    """El punto no está dentro del contorno de España."""


class DireccionNoEncontrada(Exception):
    """La geocodificación no devolvió coordenadas."""


def esta_en_espana(latitud, longitud):
    return repositorio_mongo.punto_en_contorno(latitud, longitud)


def _ubicar(latitud, longitud):
    """Comprueba España y ajusta al edificio. Devuelve (lat, lon, edificio_id, ajustada)."""
    if not esta_en_espana(latitud, longitud):
        raise FueraDeCobertura
    edificio = repositorio_mongo.edificio_cercano(latitud, longitud, DISTANCIA_AJUSTE_METROS)
    if edificio is None:
        return latitud, longitud, "", False
    edificio_id, lat_edificio, lon_edificio = edificio
    return lat_edificio, lon_edificio, edificio_id, True


def _decimal(valor):
    return Decimal(str(round(valor, 6)))


def crear_tienda_pendiente(datos, origen, tipo, usuario=None, exigir_coordenadas=True):
    """Crea una tienda pendiente de moderación.

    `datos` ya viene validado por un serializador o por el cliente de openMercantil.
    Si `exigir_coordenadas` es falso y la dirección no se encuentra, la tienda
    queda pendiente sin coordenadas para que un moderador las complete.
    """
    es_mercantil = origen == Tienda.Origen.MERCANTIL
    tienda = Tienda(
        nombre=datos["nombre"],
        direccion=datos.get("direccion", ""),
        fecha_fin=datos.get("fecha_fin"),
        enlace_evidencia=datos.get("enlace_evidencia", ""),
        cif=datos.get("cif", ""),
        datos_mercantiles=datos.get("datos_mercantiles", {}),
        origen=origen,
        tipo_liquidacion=tipo,
        creada_por=usuario,
    )
    coordenadas = geocodificacion.geocodificar(tienda.direccion)
    if coordenadas is None:
        if exigir_coordenadas:
            raise DireccionNoEncontrada
        tienda.confianza = 0
    else:
        lat, lon, tienda.edificio_id, ajustada = _ubicar(*coordenadas)
        tienda.latitud, tienda.longitud = _decimal(lat), _decimal(lon)
        tienda.confianza = CONFIANZA[(ajustada, es_mercantil)]
    tienda.save()
    return tienda


def tiendas_aprobadas_en_area(sur, oeste, norte, este):
    return Tienda.objects.filter(
        estado=Tienda.Estado.APROBADA,
        latitud__range=(sur, norte),
        longitud__range=(oeste, este),
    )[:MAXIMO_TIENDAS_POR_AREA]


def tienda_aprobada(tienda_id):
    return get_object_or_404(Tienda, id=tienda_id, estado=Tienda.Estado.APROBADA)


def poligono_de(tienda):
    return repositorio_mongo.poligono_edificio(tienda.edificio_id) if tienda.edificio_id else None


def tiendas_pendientes():
    return Tienda.objects.filter(estado=Tienda.Estado.PENDIENTE).order_by("creada")


@transaction.atomic
def moderar(tienda_id, aprobar, moderador, latitud=None, longitud=None):
    tienda = get_object_or_404(Tienda.objects.select_for_update(), id=tienda_id, estado=Tienda.Estado.PENDIENTE)
    if latitud is not None and longitud is not None:
        lat, lon, tienda.edificio_id, ajustada = _ubicar(latitud, longitud)
        tienda.latitud, tienda.longitud = _decimal(lat), _decimal(lon)
        tienda.confianza = CONFIANZA[(ajustada, tienda.origen == Tienda.Origen.MERCANTIL)]
    if aprobar and tienda.latitud is None:
        raise DireccionNoEncontrada
    tienda.estado = Tienda.Estado.APROBADA if aprobar else Tienda.Estado.RECHAZADA
    tienda.moderada_por = moderador
    tienda.moderada_en = timezone.now()
    tienda.save()
    return tienda


def existe_tienda_mercantil(cif):
    return Tienda.objects.filter(origen=Tienda.Origen.MERCANTIL, cif=cif).exists()


def retirar_tiendas_mercantiles(cif):
    """Una empresa extinguida ya no puede estar liquidando: se retira del mapa."""
    return Tienda.objects.filter(
        origen=Tienda.Origen.MERCANTIL, cif=cif, estado__in=[Tienda.Estado.PENDIENTE, Tienda.Estado.APROBADA]
    ).update(estado=Tienda.Estado.RETIRADA)
