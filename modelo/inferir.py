"""Inferencia por zonas (`AGENTS.md`, apartado 9.3).

Pasos:
1. Cargar pesos con huella verificada y poner el modelo en modo evaluación.
2. Recorrer la ortofoto en recortes de 512 × 512 que se solapan 128 píxeles.
   El solape evita cortes bruscos en los bordes de cada recorte.
3. Predecir sin gradientes y sumar las probabilidades de cada píxel.
4. Elegir la clase más probable y convertir la clase edificio en polígonos.
5. Pasar los polígonos a latitud y longitud para guardarlos en MongoDB.

Tamaño recomendado de zona: hasta 5000 × 5000 píxeles, unos 1,5 km de lado.
Todo ocurre dentro de la ejecución exclusiva.
"""
import numpy as np
import rasterio
import torch
from rasterio.features import shapes
from rasterio.warp import transform_geom
from rasterio.windows import Window
from shapely.geometry import mapping, shape

from modelo.arquitectura import NUM_CLASES, DeepLabV3PlusLigero
from modelo.datos import LADO, normalizar
from modelo.ejecucion_exclusiva import ejecucion_exclusiva
from modelo.entrenar import dispositivo_cuda
from modelo.huella import cargar_verificado

SOLAPE = 128
AREA_MINIMA_M2 = 10
TOLERANCIA_SIMPLIFICACION_M = 0.5
CLASE_EDIFICIO = 1


def posiciones(longitud):
    paso = LADO - SOLAPE
    inicios = list(range(0, max(1, longitud - LADO + 1), paso))
    if inicios[-1] + LADO < longitud:
        inicios.append(longitud - LADO)
    return inicios


@torch.no_grad()
def predecir_clases(modelo, ortofoto, dispositivo):
    suma = np.zeros((NUM_CLASES, ortofoto.height, ortofoto.width), dtype=np.float16)
    for fila in posiciones(ortofoto.height):
        for columna in posiciones(ortofoto.width):
            ventana = Window(columna, fila, LADO, LADO)
            pixeles = ortofoto.read((1, 2, 3), window=ventana, boundless=True, fill_value=0).astype(np.uint8)
            entrada = normalizar(pixeles).unsqueeze(0).to(dispositivo)
            with torch.autocast(device_type="cuda", dtype=torch.float16):
                probabilidades = modelo(entrada).softmax(dim=1)[0].float().cpu().numpy()
            alto, ancho = min(LADO, ortofoto.height - fila), min(LADO, ortofoto.width - columna)
            suma[:, fila : fila + alto, columna : columna + ancho] += probabilidades[:, :alto, :ancho].astype(np.float16)
    return suma.argmax(axis=0).astype(np.uint8)


def poligonos_geograficos(clases, transformacion, crs):
    edificios = []
    mascara = clases == CLASE_EDIFICIO
    for geometria, _ in shapes(mascara.astype(np.uint8), mask=mascara, transform=transformacion):
        poligono = shape(geometria).simplify(TOLERANCIA_SIMPLIFICACION_M)
        if poligono.is_empty or poligono.area < AREA_MINIMA_M2:
            continue
        edificios.append(
            {
                "geometria": transform_geom(crs, "EPSG:4326", mapping(poligono)),
                "centroide": transform_geom(crs, "EPSG:4326", mapping(poligono.centroid)),
                "area_m2": round(poligono.area, 1),
            }
        )
    return edificios


def segmentar_ortofoto(ruta_ortofoto, ruta_pesos, huella_esperada):
    """Devuelve una lista de edificios con `geometria`, `centroide` y `area_m2`."""
    with ejecucion_exclusiva("inferencia"):
        dispositivo = dispositivo_cuda()
        modelo = DeepLabV3PlusLigero()
        modelo.load_state_dict(cargar_verificado(ruta_pesos, huella_esperada))
        modelo.to(dispositivo).eval()
        with rasterio.open(ruta_ortofoto) as ortofoto:
            if not ortofoto.crs or not ortofoto.crs.is_projected:
                raise ValueError("La ortofoto debe usar un sistema de coordenadas en metros.")
            clases = predecir_clases(modelo, ortofoto, dispositivo)
            edificios = poligonos_geograficos(clases, ortofoto.transform, ortofoto.crs)
        del modelo
        torch.cuda.empty_cache()
    return edificios
