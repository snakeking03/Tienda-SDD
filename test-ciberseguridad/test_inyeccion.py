"""Inyección en MySQL y MongoDB (OWASP A05)."""
import pytest
from rest_framework.test import APIClient

from mapas import repositorio_mongo
from mapas.models import Tienda

CARGAS_SQL = ["1 OR 1=1", "40.4; DROP TABLE mapas_tienda;--", "' UNION SELECT password FROM auth_user--"]


@pytest.mark.django_db
@pytest.mark.parametrize("carga", CARGAS_SQL)
def test_area_rechaza_texto_en_coordenadas(cliente, carga):
    respuesta = cliente.get("/api/v1/tiendas/", {"sur": carga, "oeste": -3.8, "norte": 40.5, "este": -3.6})
    assert respuesta.status_code == 400


@pytest.mark.django_db
def test_texto_malicioso_se_guarda_como_texto(usuario):
    cliente = APIClient()
    cliente.force_authenticate(usuario)
    nombre = "Robert'); DROP TABLE mapas_tienda;--"
    assert cliente.post("/api/v1/reportes/", {"nombre": nombre, "direccion": "Madrid"}, format="json").status_code == 201
    assert Tienda.objects.get().nombre == nombre


@pytest.mark.parametrize("carga", [{"$gt": 0}, "40 || 1", ["$where"]])
def test_mongodb_no_acepta_operadores(carga):
    """El repositorio convierte a número: un operador provoca un error, nunca una consulta."""
    with pytest.raises((TypeError, ValueError)):
        repositorio_mongo._punto(carga, -3.7)


@pytest.mark.django_db
def test_moderacion_exige_uuid(moderador):
    cliente = APIClient()
    cliente.force_authenticate(moderador)
    respuesta = cliente.post("/api/v1/moderacion/", {"id": {"$ne": None}, "decision": "aprobar"}, format="json")
    assert respuesta.status_code == 400
