"""Agente de competidores (`AGENTS.md`, apartado 12.1).

Fases:
1. Búsqueda: consulta un SearXNG local y obtiene enlaces. Sin modelo.
2. Descarga: lee cada página solo si `robots.txt` lo permite, con tiempo
   máximo, tamaño máximo y solo por `https`. Sin modelo.
3. Clasificación: el modelo de lenguaje decide si cada página es un
   competidor. Esta es la única fase que usa la ejecución exclusiva.
4. Escritura: sustituye la lista de enlaces de `competidores/competidores.md`.

El modelo solo recibe texto ya descargado y solo devuelve un formato validado.

Uso:
    python -m marketing.agente_competidores
"""
import argparse
import os
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx
from pydantic import BaseModel, Field

from marketing.modelo_lenguaje import consultar, crear_modelo, limpiar_texto
from modelo.ejecucion_exclusiva import ejecucion_exclusiva

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_COMPETIDORES = RAIZ / "competidores" / "competidores.md"
URL_SEARXNG = os.environ.get("SEARXNG_URL", "http://127.0.0.1:8888")
AGENTE_USUARIO = "TiendasEnLiquidacion-Investigacion/0.1 (uso no comercial)"
TAMANO_MAXIMO = 1024 * 1024
LONGITUD_TEXTO = 6000
INICIO, FIN = "<!-- inicio-enlaces -->", "<!-- fin-enlaces -->"
CONSULTAS = (
    "mapa de tiendas en liquidación",
    "liquidación por cierre tiendas cerca de mí",
    "buscador de liquidaciones y outlets España",
)


class Clasificacion(BaseModel):
    es_competidor: bool = Field(description="Verdadero si la página ofrece un servicio para encontrar liquidaciones de tiendas.")
    motivo: str = Field(max_length=200)


class _ExtractorTexto(HTMLParser):
    """Convierte HTML en texto plano e ignora guiones y estilos."""

    def __init__(self):
        super().__init__()
        self.partes, self._ignorar = [], 0

    IGNORADAS = {"script", "style", "noscript"}

    def handle_starttag(self, etiqueta, atributos):
        if etiqueta in self.IGNORADAS:
            self._ignorar += 1

    def handle_endtag(self, etiqueta):
        if etiqueta in self.IGNORADAS and self._ignorar:
            self._ignorar -= 1

    def handle_data(self, datos):
        if not self._ignorar:
            self.partes.append(datos.strip())


def buscar(consulta, cliente):
    respuesta = cliente.get(f"{URL_SEARXNG}/search", params={"q": consulta, "format": "json", "language": "es"})
    respuesta.raise_for_status()
    return [
        {"url": r["url"], "titulo": str(r.get("title", ""))[:150]}
        for r in respuesta.json().get("results", [])[:10]
        if str(r.get("url", "")).startswith("https://")
    ]


def permitido_por_robots(url, cliente):
    partes = urlparse(url)
    try:
        respuesta = cliente.get(f"https://{partes.netloc}/robots.txt")
    except httpx.HTTPError:
        return False
    if respuesta.status_code >= 400:
        return respuesta.status_code in (404, 410)
    lector = RobotFileParser()
    lector.parse(respuesta.text.splitlines())
    return lector.can_fetch(AGENTE_USUARIO, url)


def descargar_texto(url, cliente):
    if not permitido_por_robots(url, cliente):
        return None
    try:
        with cliente.stream("GET", url) as respuesta:
            if respuesta.status_code != 200 or "text/html" not in respuesta.headers.get("content-type", ""):
                return None
            contenido = b""
            for bloque in respuesta.iter_bytes():
                contenido += bloque
                if len(contenido) > TAMANO_MAXIMO:
                    return None
    except httpx.HTTPError:
        return None
    extractor = _ExtractorTexto()
    extractor.feed(contenido.decode("utf-8", errors="replace"))
    return limpiar_texto(" ".join(p for p in extractor.partes if p), LONGITUD_TEXTO)


def enlace_markdown(titulo, url):
    titulo_seguro = re.sub(r"[\[\]\(\)<>`*_#|\\]", "", titulo).strip() or urlparse(url).netloc
    url_segura = url.replace(")", "%29").replace(" ", "%20")
    return f"[{titulo_seguro}]({url_segura})"


def escribir_competidores(competidores, archivo=ARCHIVO_COMPETIDORES):
    texto = archivo.read_text(encoding="utf-8")
    if INICIO not in texto or FIN not in texto:
        raise ValueError("Faltan los marcadores de la lista de enlaces.")
    lista = "\n".join(f"{i}. {enlace_markdown(c['titulo'], c['url'])}" for i, c in enumerate(competidores, 1))
    antes, resto = texto.split(INICIO, 1)
    _, despues = resto.split(FIN, 1)
    archivo.write_text(f"{antes}{INICIO}\n{lista or 'Sin resultados en la última ejecución.'}\n{FIN}{despues}", encoding="utf-8")


def ejecutar(consultas=CONSULTAS):
    with httpx.Client(timeout=10, follow_redirects=False, headers={"User-Agent": AGENTE_USUARIO}) as cliente:
        candidatos = {r["url"]: r for consulta in consultas for r in buscar(consulta, cliente)}
        paginas = [(c, descargar_texto(url, cliente)) for url, c in candidatos.items()]
    paginas = [(c, texto) for c, texto in paginas if texto]

    competidores = []
    with ejecucion_exclusiva("agente_competidores"):
        modelo = crear_modelo()
        for candidato, texto in paginas:
            resultado = consultar(
                modelo, Clasificacion, "Decide si esta página es un competidor de un mapa de tiendas en liquidación.", texto
            )
            if resultado.es_competidor:
                competidores.append(candidato)
    escribir_competidores(competidores)
    return len(competidores)


def main():
    analizador = argparse.ArgumentParser(description="Busca competidores y actualiza competidores/competidores.md.")
    analizador.add_argument("--consulta", action="append", help="Consulta de búsqueda; se puede repetir.")
    argumentos = analizador.parse_args()
    total = ejecutar(tuple(argumentos.consulta) if argumentos.consulta else CONSULTAS)
    print(f"Competidores encontrados: {total}")


if __name__ == "__main__":
    main()
