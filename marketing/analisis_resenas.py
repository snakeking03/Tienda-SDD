"""Análisis de reseñas (`AGENTS.md`, apartado 12.2).

Fases:
1. Anonimizar: quita correos, teléfonos y enlaces de cada reseña.
2. Analizar: el modelo agrupa las reseñas por lotes en categorías con una
   mejora propuesta. Usa la ejecución exclusiva.
3. Filtrar: descarta cualquier texto que copie un fragmento literal de una
   reseña, para que ninguna reseña llegue al modo plan de Claude Code.
4. Escribir: `posibles_mejoras/mejoras_desde_resenas.md`, como lista ordenada.

Lo llama el trabajador de Django con `textos_anonimos()`; no lee MySQL.
"""
import re
from pathlib import Path

from pydantic import BaseModel, Field

from marketing.modelo_lenguaje import consultar, crear_modelo, limpiar_texto
from modelo.ejecucion_exclusiva import ejecucion_exclusiva

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_MEJORAS = RAIZ / "posibles_mejoras" / "mejoras_desde_resenas.md"
TAMANO_LOTE = 50
LONGITUD_COPIA = 40
_DATOS_PERSONALES = re.compile(r"\S+@\S+|\+?\d[\d\s.-]{7,}\d|https?://\S+")
_MARCADO = re.compile(r"[`<>#\[\]|*_\\]")


class Categoria(BaseModel):
    nombre: str = Field(max_length=60)
    frecuencia: int = Field(ge=1)
    mejora: str = Field(max_length=300)


class Analisis(BaseModel):
    categorias: list[Categoria] = Field(max_length=10)


def anonimizar(texto):
    return _DATOS_PERSONALES.sub("[retirado]", limpiar_texto(texto, 1000))


def copia_literal(propuesta, resenas):
    """Verdadero si la propuesta contiene 40 caracteres seguidos de alguna reseña."""
    propuesta = propuesta.lower()
    for resena in resenas:
        resena = resena.lower()
        for inicio in range(0, max(1, len(resena) - LONGITUD_COPIA + 1), 10):
            fragmento = resena[inicio : inicio + LONGITUD_COPIA]
            if len(fragmento) == LONGITUD_COPIA and fragmento in propuesta:
                return True
    return False


def combinar(analisis, resenas):
    categorias = {}
    for resultado in analisis:
        for c in resultado.categorias:
            nombre, mejora = _MARCADO.sub("", c.nombre).strip(), _MARCADO.sub("", c.mejora).strip()
            if not nombre or copia_literal(nombre, resenas) or copia_literal(mejora, resenas):
                continue
            clave = nombre.lower()
            if clave in categorias:  # misma categoría en otro lote: se suman menciones y se conserva la primera redacción
                primero, frecuencia, primera_mejora = categorias[clave]
                categorias[clave] = (primero, frecuencia + c.frecuencia, primera_mejora)
            else:
                categorias[clave] = (nombre, c.frecuencia, mejora)
    return sorted(categorias.values(), key=lambda c: c[1], reverse=True)


def escribir(categorias, archivo=ARCHIVO_MEJORAS):
    lineas = [
        "# Mejoras desde reseñas",
        "",
        "Archivo generado por el agente local. Revísalo antes de usarlo en el modo plan de Claude Code.",
        "No contiene reseñas literales.",
        "",
    ]
    lineas += [f"{i}. **{n}** ({f} menciones): {m}" for i, (n, f, m) in enumerate(categorias, 1)] or ["Sin categorías."]
    archivo.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def analizar_y_guardar(resenas):
    """`resenas` es una lista de diccionarios con `texto` y `puntuacion`. Devuelve el número de categorías."""
    textos = [anonimizar(r["texto"]) for r in resenas]
    lotes = [textos[i : i + TAMANO_LOTE] for i in range(0, len(textos), TAMANO_LOTE)]
    resultados = []
    with ejecucion_exclusiva("analisis_resenas"):
        modelo = crear_modelo()
        for lote in lotes:
            datos = "\n".join(f"- {t}" for t in lote)
            tarea = "Agrupa estas reseñas de una aplicación en categorías y propone una mejora por categoría, con tus palabras."
            resultados.append(consultar(modelo, Analisis, tarea, datos))
    categorias = combinar(resultados, textos)
    escribir(categorias)
    return len(categorias)
