"""Rutas públicas, reportes y moderación (`AGENTS.md`, apartados 6 y 8.2)."""
import pytest

from dobles import entrar
from mapas.models import Tienda

AREA_MADRID = {"sur": 40.3, "oeste": -3.8, "norte": 40.5, "este": -3.6}


def crear_tienda(estado, latitud=40.4168, longitud=-3.7038):
    return Tienda.objects.create(
        nombre="Tienda",
        latitud=latitud,
        longitud=longitud,
        estado=estado,
        origen=Tienda.Origen.USUARIO,
        tipo_liquidacion=Tienda.Tipo.EXISTENCIAS,
    )


@pytest.mark.django_db
def test_mapa_solo_muestra_aprobadas(cliente):
    aprobada = crear_tienda(Tienda.Estado.APROBADA)
    crear_tienda(Tienda.Estado.PENDIENTE)
    respuesta = cliente.get("/api/v1/tiendas/", AREA_MADRID)
    assert respuesta.status_code == 200
    assert [t["id"] for t in respuesta.json()["tiendas"]] == [str(aprobada.id)]


@pytest.mark.django_db
def test_area_vacia_devuelve_lista_vacia(cliente):
    respuesta = cliente.get("/api/v1/tiendas/", AREA_MADRID)
    assert respuesta.json() == {"tiendas": []}


@pytest.mark.django_db
def test_area_demasiado_grande_se_rechaza(cliente):
    respuesta = cliente.get("/api/v1/tiendas/", {"sur": 36, "oeste": -9, "norte": 43, "este": 3})
    assert respuesta.status_code == 400


@pytest.mark.django_db
def test_detalle_de_pendiente_no_existe(cliente):
    assert cliente.get(f"/api/v1/tiendas/{crear_tienda(Tienda.Estado.PENDIENTE).id}/").status_code == 404


@pytest.mark.django_db
def test_reporte_queda_pendiente(cliente, usuario):
    token = entrar(cliente, usuario, "contrasena-larga-1")
    respuesta = cliente.post(
        "/api/v1/reportes/", {"nombre": "Zapatos Luz", "direccion": "Gran Vía 1, Madrid"}, format="json", HTTP_X_CSRFTOKEN=token
    )
    assert respuesta.status_code == 201
    tienda = Tienda.objects.get()
    assert tienda.estado == Tienda.Estado.PENDIENTE
    assert tienda.creada_por == usuario
    assert tienda.confianza == 40  # sin edificio cercano


@pytest.mark.django_db
def test_reporte_fuera_de_espana_se_rechaza(cliente, usuario, monkeypatch):
    from mapas import geocodificacion

    # París queda fuera del rectángulo de prueba. Lisboa se prueba con el contorno real en test_cobertura.py.
    monkeypatch.setattr(geocodificacion, "geocodificar", lambda d: (48.8566, 2.3522))
    token = entrar(cliente, usuario, "contrasena-larga-1")
    respuesta = cliente.post(
        "/api/v1/reportes/", {"nombre": "X", "direccion": "París"}, format="json", HTTP_X_CSRFTOKEN=token
    )
    assert respuesta.status_code == 400
    assert not Tienda.objects.exists()


@pytest.mark.django_db
def test_moderador_aprueba_y_se_publica(cliente, moderador):
    pendiente = crear_tienda(Tienda.Estado.PENDIENTE)
    token = entrar(cliente, moderador, "contrasena-larga-2")
    respuesta = cliente.post(
        "/api/v1/moderacion/", {"id": str(pendiente.id), "decision": "aprobar"}, format="json", HTTP_X_CSRFTOKEN=token
    )
    assert respuesta.status_code == 200
    pendiente.refresh_from_db()
    assert pendiente.estado == Tienda.Estado.APROBADA
    assert pendiente.moderada_por == moderador


@pytest.mark.django_db
def test_no_se_aprueba_sin_coordenadas(cliente, moderador):
    sin_coordenadas = crear_tienda(Tienda.Estado.PENDIENTE, latitud=None, longitud=None)
    token = entrar(cliente, moderador, "contrasena-larga-2")
    respuesta = cliente.post(
        "/api/v1/moderacion/", {"id": str(sin_coordenadas.id), "decision": "aprobar"}, format="json", HTTP_X_CSRFTOKEN=token
    )
    assert respuesta.status_code == 400


@pytest.mark.django_db
def test_resenas_publicas_sin_autor(cliente, usuario):
    token = entrar(cliente, usuario, "contrasena-larga-1")
    cliente.post("/api/v1/resenas/", {"texto": "Muy útil", "puntuacion": 5}, format="json", HTTP_X_CSRFTOKEN=token)
    resena = cliente.get("/api/v1/resenas/").json()["results"][0]
    assert set(resena) == {"id", "texto", "puntuacion", "creada"}
