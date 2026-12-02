"""Autenticación (OWASP A07): límite de intentos, token contra falsificación y cookies."""
import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def limpiar_contadores():
    cache.clear()
    yield
    cache.clear()


@pytest.mark.django_db
def test_limite_de_intentos_de_inicio_de_sesion(cliente, usuario):
    token = cliente.get("/api/v1/cuentas/sesion/").json()["csrf"]
    codigos = [
        cliente.post(
            "/api/v1/cuentas/sesion/", {"usuario": "ana", "contrasena": "mala"}, format="json", HTTP_X_CSRFTOKEN=token
        ).status_code
        for _ in range(6)
    ]
    assert codigos[:5] == [400] * 5
    assert codigos[5] == 429


@pytest.mark.django_db
def test_inicio_de_sesion_exige_token(cliente, usuario):
    cliente.get("/api/v1/cuentas/sesion/")
    respuesta = cliente.post("/api/v1/cuentas/sesion/", {"usuario": "ana", "contrasena": "contrasena-larga-1"}, format="json")
    assert respuesta.status_code == 403


@pytest.mark.django_db
def test_error_no_revela_que_dato_fallo(cliente, usuario):
    token = cliente.get("/api/v1/cuentas/sesion/").json()["csrf"]
    sin_usuario = cliente.post(
        "/api/v1/cuentas/sesion/", {"usuario": "nadie", "contrasena": "x"}, format="json", HTTP_X_CSRFTOKEN=token
    ).json()
    mala_clave = cliente.post(
        "/api/v1/cuentas/sesion/", {"usuario": "ana", "contrasena": "x"}, format="json", HTTP_X_CSRFTOKEN=token
    ).json()
    assert sin_usuario == mala_clave


@pytest.mark.django_db
def test_cookies_httponly_y_samesite(cliente, usuario):
    token = cliente.get("/api/v1/cuentas/sesion/").json()["csrf"]
    respuesta = cliente.post(
        "/api/v1/cuentas/sesion/", {"usuario": "ana", "contrasena": "contrasena-larga-1"}, format="json", HTTP_X_CSRFTOKEN=token
    )
    for nombre in ("sessionid", "csrftoken"):
        cookie = respuesta.cookies[nombre]
        assert cookie["httponly"] and cookie["samesite"] == "Lax"
