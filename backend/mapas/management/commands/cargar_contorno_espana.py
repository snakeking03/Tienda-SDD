"""Carga el contorno de España en MongoDB desde un archivo GeoJSON.

El archivo lo descarga el propietario desde una fuente pública con licencia
comprobada. Debe incluir península, Baleares, Canarias, Ceuta y Melilla, y
conviene que traiga un pequeño margen en costas y fronteras.
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from mapas import repositorio_mongo

TIPOS_VALIDOS = {"Polygon", "MultiPolygon"}
TAMANO_MAXIMO = 200 * 1024 * 1024


class Command(BaseCommand):
    help = "Sustituye el contorno de España guardado en MongoDB."

    def add_arguments(self, parser):
        parser.add_argument("archivo", type=Path)
        parser.add_argument("--fuente", required=True, help="Nombre y licencia de la fuente, para la atribución.")

    def handle(self, *args, **opciones):
        archivo = opciones["archivo"]
        if not archivo.is_file() or archivo.stat().st_size > TAMANO_MAXIMO:
            raise CommandError("El archivo no existe o supera 200 MB.")
        datos = json.loads(archivo.read_text(encoding="utf-8"))
        elementos = datos.get("features", [datos]) if isinstance(datos, dict) else []
        geometrias = [
            e.get("geometry", e) for e in elementos if isinstance(e, dict) and e.get("geometry", e).get("type") in TIPOS_VALIDOS
        ]
        if not geometrias:
            raise CommandError("El archivo no contiene polígonos.")
        repositorio_mongo.reemplazar_contorno(geometrias, opciones["fuente"])
        self.stdout.write(f"Contorno cargado: {len(geometrias)} geometrías.")
