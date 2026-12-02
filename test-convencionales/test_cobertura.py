"""Cobertura de España con el contorno real (`AGENTS.md`, apartado 16).

Necesita MongoDB con el contorno cargado mediante `cargar_contorno_espana`.
Si no está disponible, la prueba se marca como omitida, no como superada.
"""
import pytest

ACEPTAR = {
    "Madrid": (40.4168, -3.7038),
    "Las Palmas de Gran Canaria": (28.1235, -15.4363),
    "Palma": (39.5696, 2.6502),
    "Ceuta": (35.8894, -5.3213),
    "Melilla": (35.2923, -2.9381),
    "Irún": (43.3390, -1.7896),
}
RECHAZAR = {
    "Lisboa": (38.7223, -9.1393),
    "Perpiñán": (42.6887, 2.8948),
    "Tánger": (35.7595, -5.8340),
    "Andorra la Vieja": (42.5063, 1.5218),
}


@pytest.fixture
def contorno_real(monkeypatch):
    """Deshace el doble de conftest y usa MongoDB de verdad."""
    import importlib

    from mapas import repositorio_mongo

    real = importlib.reload(repositorio_mongo)
    try:
        real._base().client.admin.command("ping")
        if real._base().contorno_espana.estimated_document_count() == 0:
            pytest.skip("El contorno de España no está cargado en MongoDB.")
    except Exception:
        pytest.skip("MongoDB no está disponible.")
    return real


@pytest.mark.parametrize("ciudad", ACEPTAR)
def test_acepta(contorno_real, ciudad):
    from mapas.services import esta_en_espana

    assert esta_en_espana(*ACEPTAR[ciudad])


@pytest.mark.parametrize("ciudad", RECHAZAR)
def test_rechaza(contorno_real, ciudad):
    from mapas.services import esta_en_espana

    assert not esta_en_espana(*RECHAZAR[ciudad])
