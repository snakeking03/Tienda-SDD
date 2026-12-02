"""Empresas en liquidación desde openMercantil (`AGENTS.md`, apartado 11).

Componentes:
1. `ClienteOpenMercantil`: peticiones de solo lectura con tiempo máximo, tamaño
   máximo, una petición por segundo y presupuesto diario.
2. Funciones puras de clasificación: tipo de acto, comercio al por menor e
   identificador fiscal de sociedad.
3. `datos_permitidos`: lista blanca de campos. Nada de personas físicas.
4. `procesar_dia`: une todo y crea tiendas pendientes de moderación.

No usa ningún modelo de inteligencia artificial.
"""
import logging
import re
import time
import unicodedata

import httpx
from django.conf import settings

from mapas import services
from mapas.models import Tienda

registro = logging.getLogger(__name__)

PRESUPUESTO_DIARIO = 200
MAXIMO_EMPRESAS_DIA = 90  # 1 resumen + 2 peticiones por empresa = 181 como máximo
TAMANO_MAXIMO_RESPUESTA = 5 * 1024 * 1024
INTERVALO_MINIMO = 1.0

LIQUIDACION = "liquidacion"
EXTINCION = "extincion"

_PATRON_EXTINCION = re.compile(r"\bextincion\b")
_PATRON_LIQUIDACION = re.compile(r"\b(disolucion|liquidacion|liquidador)\b")
# Sociedades: letra inicial de persona jurídica. Excluye DNI y NIE de personas físicas.
_PATRON_CIF_SOCIEDAD = re.compile(r"[ABCDEFGHJNPQRSUVW]\d{7}[0-9A-J]")
_PATRON_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_PATRON_NOMBRE_EN_TEXTO = re.compile(r"^\s*\d+\s*-\s*(.{2,150}?)\.\s")


class PresupuestoAgotado(Exception):
    """Se alcanzó el límite diario o el servicio pidió esperar."""


def _normalizar(texto):
    sin_tildes = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return sin_tildes.lower()


def clasificar_acto(evento):
    """Devuelve EXTINCION, LIQUIDACION o None. La extinción tiene prioridad."""
    texto = _normalizar(" ".join(str(evento.get(c) or "") for c in ("type", "act_type", "title", "text")))
    if _PATRON_EXTINCION.search(texto):
        return EXTINCION
    if _PATRON_LIQUIDACION.search(texto):
        return LIQUIDACION
    return None


def nombre_empresa(evento):
    """El nombre está en `title`; si no, al principio del texto del acto."""
    titulo = (evento.get("title") or "").strip()
    if titulo:
        return titulo[:150]
    coincidencia = _PATRON_NOMBRE_EN_TEXTO.match(evento.get("text") or "")
    return coincidencia.group(1).strip() if coincidencia else None


def es_comercio_minorista(cnae):
    return str(cnae or "").replace(".", "").startswith("47")


def es_cif_sociedad(cif):
    return bool(cif) and bool(_PATRON_CIF_SOCIEDAD.fullmatch(cif))


def datos_permitidos(ficha, evento):
    """Lista blanca de campos. Nunca copia `officers`, `text` ni nombres de personas."""
    empresa = ficha.get("company") or {}
    direccion = empresa.get("address") or ""
    return {
        "nombre": str(empresa.get("name") or "")[:150],
        "cif": str(empresa.get("cif") or "")[:9],
        "direccion": str(direccion)[:250] if isinstance(direccion, str) else "",
        "enlace_evidencia": str(evento.get("source_url") or "")[:500]
        if str(evento.get("source_url") or "").startswith("https://")
        else "",
        "datos_mercantiles": {
            "estado": str(empresa.get("status") or "")[:40],
            "fecha_acto": str(evento.get("date") or "")[:10],
            "cnae": str(empresa.get("cnae") or "")[:10],
            "provincia": str(empresa.get("province") or "")[:60],
            "slug": str(empresa.get("slug") or "")[:150],
        },
    }


class ClienteOpenMercantil:
    def __init__(self, presupuesto=PRESUPUESTO_DIARIO, cliente_http=None):
        self.restantes = presupuesto
        self._ultima = 0.0
        self._http = cliente_http or httpx.Client(
            base_url=settings.OPENMERCANTIL_URL,
            timeout=15,
            headers={"User-Agent": settings.IDENTIFICACION_CLIENTE, "Accept": "application/json"},
        )

    def _obtener(self, ruta, parametros=None):
        if self.restantes <= 0:
            raise PresupuestoAgotado
        espera = INTERVALO_MINIMO - (time.monotonic() - self._ultima)
        if espera > 0:
            time.sleep(espera)
        self._ultima = time.monotonic()
        self.restantes -= 1
        respuesta = self._http.get(ruta, params=parametros)
        if respuesta.status_code == 429:
            raise PresupuestoAgotado
        if respuesta.status_code == 404:
            return None
        respuesta.raise_for_status()
        if len(respuesta.content) > TAMANO_MAXIMO_RESPUESTA:
            raise ValueError("Respuesta demasiado grande")
        datos = respuesta.json()
        if not isinstance(datos, dict):
            raise ValueError("Respuesta con forma inesperada")
        return datos

    def resumen_diario(self, fecha):
        return self._obtener(f"/api/v1/daily/{fecha.isoformat()}")

    def buscar_empresa(self, nombre):
        """Devuelve el `slug` de la coincidencia exacta por nombre, o None."""
        datos = self._obtener("/api/v1/search", {"q": nombre[:120], "limit": 5})
        for item in (datos or {}).get("items", []):
            if _normalizar(item.get("name")) == _normalizar(nombre) and _PATRON_SLUG.fullmatch(item.get("slug") or ""):
                return item["slug"]
        return None

    def ficha_empresa(self, slug):
        return self._obtener(f"/api/v1/company/{slug}")


def _candidatos(resumen):
    """Agrupa los eventos por empresa. Si alguno es extinción, gana la extinción."""
    por_empresa = {}
    for evento in (resumen or {}).get("events", []):
        if not isinstance(evento, dict):
            continue
        tipo, nombre = clasificar_acto(evento), nombre_empresa(evento)
        if tipo and nombre:
            anterior = por_empresa.get(nombre)
            if anterior is None or tipo == EXTINCION:
                por_empresa[nombre] = (tipo, evento)
    return por_empresa


def _procesar_empresa(cliente, nombre, tipo, evento):
    """Devuelve el contador que corresponde: `creadas`, `retiradas` o `descartadas`."""
    slug = cliente.buscar_empresa(nombre)
    ficha = cliente.ficha_empresa(slug) if slug else None
    datos = datos_permitidos(ficha, evento) if ficha else None
    if not datos or not es_cif_sociedad(datos["cif"]):
        return "descartadas"
    if tipo == EXTINCION:
        return "retiradas" if services.retirar_tiendas_mercantiles(datos["cif"]) else "descartadas"
    if not es_comercio_minorista(datos["datos_mercantiles"]["cnae"]) or services.existe_tienda_mercantil(datos["cif"]):
        return "descartadas"
    try:
        services.crear_tienda_pendiente(datos, Tienda.Origen.MERCANTIL, Tienda.Tipo.SOCIETARIA, exigir_coordenadas=False)
    except services.FueraDeCobertura:
        return "descartadas"
    return "creadas"


def procesar_dia(fecha, cliente=None, maximo_empresas=MAXIMO_EMPRESAS_DIA):
    """Devuelve un resumen con contadores. Nunca supera el presupuesto del cliente."""
    cliente = cliente or ClienteOpenMercantil()
    resultado = {"creadas": 0, "retiradas": 0, "descartadas": 0, "sin_presupuesto": False}
    try:
        candidatos = _candidatos(cliente.resumen_diario(fecha))
        for nombre, (tipo, evento) in list(candidatos.items())[:maximo_empresas]:
            try:
                resultado[_procesar_empresa(cliente, nombre, tipo, evento)] += 1
            except (httpx.HTTPError, ValueError):
                registro.warning("Respuesta no válida de openMercantil; se descarta la empresa")
                resultado["descartadas"] += 1
    except (httpx.HTTPError, ValueError):
        registro.warning("No se pudo leer el resumen diario de openMercantil")
    except PresupuestoAgotado:
        resultado["sin_presupuesto"] = True
        registro.warning("Presupuesto de openMercantil agotado")
    return resultado
