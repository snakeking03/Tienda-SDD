"""Dobles comunes: sustituyen MongoDB y Nominatim para que las pruebas no salgan a la red."""
import pytest
from django.contrib.auth.models import Group, User
from rest_framework.test import APIClient

from cuentas.permisos import GRUPO_MODERADORES

# Rectángulo simplificado de la península para las pruebas unitarias.
# La prueba con el contorno real está en test_cobertura.py.
PENINSULA = {"sur": 36.0, "oeste": -9.3, "norte": 43.8, "este": 3.3}
MADRID = (40.4168, -3.7038)


def dentro_de_prueba(latitud, longitud):
    return PENINSULA["sur"] <= latitud <= PENINSULA["norte"] and PENINSULA["oeste"] <= longitud <= PENINSULA["este"]


@pytest.fixture(autouse=True)
def sin_servicios_externos(monkeypatch):
    from mapas import geocodificacion, repositorio_mongo

    monkeypatch.setattr(repositorio_mongo, "punto_en_contorno", dentro_de_prueba)
    monkeypatch.setattr(repositorio_mongo, "edificio_cercano", lambda lat, lon, d: None)
    monkeypatch.setattr(repositorio_mongo, "poligono_edificio", lambda i: None)
    monkeypatch.setattr(geocodificacion, "geocodificar", lambda direccion: MADRID if direccion else None)


@pytest.fixture
def cliente():
    return APIClient(enforce_csrf_checks=True)


@pytest.fixture
def usuario(db):
    return User.objects.create_user("ana", password="contrasena-larga-1")


@pytest.fixture
def moderador(db):
    persona = User.objects.create_user("modera", password="contrasena-larga-2")
    persona.groups.add(Group.objects.create(name=GRUPO_MODERADORES))
    return persona


def entrar(cliente, persona, contrasena):
    """Inicia sesión como lo haría React: pide el token y lo envía en la cabecera."""
    token = cliente.get("/api/v1/cuentas/sesion/").json()["csrf"]
    respuesta = cliente.post(
        "/api/v1/cuentas/sesion/",
        {"usuario": persona.username, "contrasena": contrasena},
        format="json",
        HTTP_X_CSRFTOKEN=token,
    )
    assert respuesta.status_code == 200
    return respuesta.json()["csrf"]
