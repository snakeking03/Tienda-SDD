"""Máscaras de entrenamiento desde polígonos de OpenStreetMap.

Entrada: una ortofoto en un sistema de coordenadas en metros, por ejemplo
ETRS89 UTM 30N, y un GeoJSON de edificios de OpenStreetMap en latitud y
longitud. Salida: una máscara con el mismo tamaño y georreferencia que la
ortofoto, con 0 = fondo, 1 = edificio y 2 = borde.

El borde es una franja de `ancho_borde` metros sobre el contorno de cada
edificio. Separa edificios pegados, que de otro modo se fundirían en uno.

Uso:
    python -m modelo.etiquetas_osm ortofoto.tif edificios.geojson mascara.tif
"""
import argparse
import json

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from shapely.geometry import mapping, shape

FONDO, EDIFICIO, BORDE = 0, 1, 2


def generar_mascara(ruta_ortofoto, ruta_geojson, ruta_salida, ancho_borde=1.0):
    with rasterio.open(ruta_ortofoto) as ortofoto:
        if not ortofoto.crs or not ortofoto.crs.is_projected:
            raise ValueError("La ortofoto debe usar un sistema de coordenadas en metros.")
        perfil = ortofoto.profile
        forma, transformacion, crs = (ortofoto.height, ortofoto.width), ortofoto.transform, ortofoto.crs

    with open(ruta_geojson, encoding="utf-8") as archivo:
        elementos = json.load(archivo).get("features", [])
    edificios = [
        shape(transform_geom("EPSG:4326", crs, e["geometry"]))
        for e in elementos
        if e.get("geometry", {}).get("type") in {"Polygon", "MultiPolygon"}
    ]

    mascara = np.full(forma, FONDO, dtype=np.uint8)
    if edificios:
        rasterize([(mapping(e), EDIFICIO) for e in edificios], out=mascara, transform=transformacion)
        bordes = [(mapping(e.boundary.buffer(ancho_borde / 2)), BORDE) for e in edificios]
        rasterize(bordes, out=mascara, transform=transformacion)

    perfil.update(count=1, dtype="uint8", nodata=None, compress="deflate")
    with rasterio.open(ruta_salida, "w", **perfil) as salida:
        salida.write(mascara, 1)
    return len(edificios)


def main():
    analizador = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analizador.add_argument("ortofoto")
    analizador.add_argument("geojson")
    analizador.add_argument("salida")
    analizador.add_argument("--ancho-borde", type=float, default=1.0, help="Metros de franja de borde.")
    argumentos = analizador.parse_args()
    total = generar_mascara(argumentos.ortofoto, argumentos.geojson, argumentos.salida, argumentos.ancho_borde)
    print(f"Máscara generada con {total} edificios.")


if __name__ == "__main__":
    main()
