"""openMercantil con respuestas simuladas (`AGENTS.md`, apartado 16)."""
from datetime import date

import pytest

from mapas import openmercantil
from mapas.models import Tienda

LIQUIDADOR = "PONS TALENS ANA"


class ClienteFalso(openmercantil.ClienteOpenMercantil):
    """Responde como openMercantil y cuenta las peticiones, sin red ni esperas."""

    def __init__(self, eventos, fichas, presupuesto=openmercantil.PRESUPUESTO_DIARIO):
        self.restantes, self.peticiones = presupuesto, 0
        self.eventos, self.fichas = eventos, fichas

    def _gastar(self):
        if self.restantes <= 0:
            raise openmercantil.PresupuestoAgotado
        self.restantes -= 1
        self.peticiones += 1

    def resumen_diario(self, fecha):
        self._gastar()
        return {"events": self.eventos}

    def buscar_empresa(self, nombre):
        self._gastar()
        return nombre.lower().replace(" ", "-") if nombre in self.fichas else None

    def ficha_empresa(self, slug):
        self._gastar()
        return next(f for n, f in self.fichas.items() if n.lower().replace(" ", "-") == slug)


def evento(nombre, texto):
    return {"title": nombre, "text": texto, "date": "2026-10-23", "source_url": "https://www.boe.es/borme/x.pdf"}


def ficha(nombre, cif, cnae):
    return {
        "company": {"name": nombre, "cif": cif, "cnae": cnae, "status": "DISOLUCION", "address": "Calle Mayor 1, Madrid"},
        "officers": [{"name": LIQUIDADOR, "role": "Liquidador"}],
    }


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("Disolución. Voluntaria.", openmercantil.LIQUIDACION),
        (f"Nombramientos. Liquidador: {LIQUIDADOR}.", openmercantil.LIQUIDACION),
        ("Disolución. Voluntaria. Extinción.", openmercantil.EXTINCION),
        ("Nombramientos. Apoderado: X.", None),
    ],
)
def test_clasifica_actos(texto, esperado):
    assert openmercantil.clasificar_acto({"text": texto}) == esperado


def test_solo_cif_de_sociedad():
    assert openmercantil.es_cif_sociedad("B12345678")
    assert not openmercantil.es_cif_sociedad("12345678Z")  # DNI de persona física
    assert not openmercantil.es_cif_sociedad("X1234567L")  # NIE de persona física


def test_comercio_minorista():
    assert openmercantil.es_comercio_minorista("4771")
    assert openmercantil.es_comercio_minorista("47.71")
    assert not openmercantil.es_comercio_minorista("6201")


@pytest.mark.django_db
def test_crea_tienda_societaria_sin_datos_de_personas():
    cliente = ClienteFalso(
        [evento("MODAS SOL SL", f"Disolución. Nombramientos. Liquidador: {LIQUIDADOR}.")],
        {"MODAS SOL SL": ficha("MODAS SOL SL", "B12345678", "4771")},
    )
    resultado = openmercantil.procesar_dia(date(2026, 10, 23), cliente)
    assert resultado["creadas"] == 1
    tienda = Tienda.objects.get()
    assert tienda.tipo_liquidacion == Tienda.Tipo.SOCIETARIA
    assert tienda.estado == Tienda.Estado.PENDIENTE
    assert tienda.confianza <= 30
    guardado = str({campo.name: getattr(tienda, campo.name) for campo in Tienda._meta.fields})
    assert LIQUIDADOR not in guardado


@pytest.mark.django_db
def test_descarta_empresa_sin_codigo_47():
    cliente = ClienteFalso([evento("SOFT SL", "Disolución.")], {"SOFT SL": ficha("SOFT SL", "B87654321", "6201")})
    assert openmercantil.procesar_dia(date(2026, 10, 23), cliente)["descartadas"] == 1
    assert not Tienda.objects.exists()


@pytest.mark.django_db
def test_extincion_retira_la_tienda():
    Tienda.objects.create(
        nombre="MODAS SOL SL",
        cif="B12345678",
        origen=Tienda.Origen.MERCANTIL,
        tipo_liquidacion=Tienda.Tipo.SOCIETARIA,
        estado=Tienda.Estado.APROBADA,
    )
    cliente = ClienteFalso([evento("MODAS SOL SL", "Extinción.")], {"MODAS SOL SL": ficha("MODAS SOL SL", "B12345678", "4771")})
    assert openmercantil.procesar_dia(date(2026, 10, 23), cliente)["retiradas"] == 1
    assert Tienda.objects.get().estado == Tienda.Estado.RETIRADA


@pytest.mark.django_db
def test_nunca_supera_el_presupuesto_diario():
    nombres = [f"TIENDA {i} SL" for i in range(150)]
    fichas = {n: ficha(n, f"B{10000000 + i:08d}"[:9], "4771") for i, n in enumerate(nombres)}
    cliente = ClienteFalso([evento(n, "Disolución.") for n in nombres], fichas)
    openmercantil.procesar_dia(date(2026, 10, 23), cliente)
    assert cliente.peticiones <= openmercantil.PRESUPUESTO_DIARIO
    assert cliente.peticiones == 1 + 2 * openmercantil.MAXIMO_EMPRESAS_DIA


@pytest.mark.django_db
def test_presupuesto_agotado_detiene_sin_error():
    cliente = ClienteFalso([evento("A SL", "Disolución.")], {"A SL": ficha("A SL", "B12345678", "4771")}, presupuesto=2)
    assert openmercantil.procesar_dia(date(2026, 10, 23), cliente)["sin_presupuesto"] is True
