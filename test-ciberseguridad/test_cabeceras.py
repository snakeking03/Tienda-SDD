"""Cabeceras de seguridad en todas las respuestas."""
import pytest

ESPERADAS = {
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
    "Cross-Origin-Opener-Policy": "same-origin",
}


@pytest.mark.django_db
@pytest.mark.parametrize("ruta", ["/api/v1/cuentas/sesion/", "/api/v1/resenas/", "/no-existe/"])
def test_cabeceras(cliente, ruta):
    respuesta = cliente.get(ruta)
    for cabecera, valor in ESPERADAS.items():
        assert respuesta.headers.get(cabecera) == valor
    politica = respuesta.headers.get("Content-Security-Policy", "")
    assert "default-src 'self'" in politica and "frame-ancestors 'none'" in politica


@pytest.mark.django_db
def test_solo_json_sin_interfaz_navegable(cliente):
    respuesta = cliente.get("/api/v1/resenas/", HTTP_ACCEPT="text/html")
    assert respuesta.status_code == 406 or respuesta["Content-Type"].startswith("application/json")
