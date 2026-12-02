"""Control de acceso roto (OWASP A01): nadie llega a lo que no le corresponde."""
import pytest
from rest_framework.test import APIClient

from mapas.models import Tienda


def pendiente():
    return Tienda.objects.create(
        nombre="Pendiente", origen=Tienda.Origen.USUARIO, tipo_liquidacion=Tienda.Tipo.EXISTENCIAS, latitud=40.4, longitud=-3.7
    )


@pytest.mark.django_db
def test_anonimo_no_reporta(cliente):
    assert cliente.post("/api/v1/reportes/", {"nombre": "x", "direccion": "y"}, format="json").status_code == 403


@pytest.mark.django_db
def test_usuario_normal_no_modera(usuario):
    cliente = APIClient()
    cliente.force_authenticate(usuario)
    tienda = pendiente()
    assert cliente.get("/api/v1/moderacion/").status_code == 403
    respuesta = cliente.post("/api/v1/moderacion/", {"id": str(tienda.id), "decision": "aprobar"}, format="json")
    assert respuesta.status_code == 403
    tienda.refresh_from_db()
    assert tienda.estado == Tienda.Estado.PENDIENTE


@pytest.mark.django_db
def test_ficha_pendiente_invisible_aunque_se_conozca_el_identificador(cliente):
    assert cliente.get(f"/api/v1/tiendas/{pendiente().id}/").status_code == 404


@pytest.mark.django_db
def test_identificador_no_valido_no_llega_a_la_vista(cliente):
    assert cliente.get("/api/v1/tiendas/1/").status_code == 404
    assert cliente.get("/api/v1/tiendas/../../etc/passwd/").status_code == 404


@pytest.mark.django_db
def test_campos_protegidos_no_se_asignan(usuario):
    cliente = APIClient()
    cliente.force_authenticate(usuario)
    cliente.post(
        "/api/v1/reportes/",
        {"nombre": "x", "direccion": "Madrid", "estado": "aprobada", "confianza": 100, "origen": "mercantil"},
        format="json",
    )
    tienda = Tienda.objects.get()
    assert (tienda.estado, tienda.origen) == (Tienda.Estado.PENDIENTE, Tienda.Origen.USUARIO)
    assert tienda.confianza != 100


@pytest.mark.django_db
def test_administrador_en_ruta_secreta(cliente):
    assert cliente.get("/admin/").status_code == 404
