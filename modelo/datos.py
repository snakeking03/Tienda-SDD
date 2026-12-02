"""Conjunto de datos de entrenamiento (`AGENTS.md`, apartado 9.2, pasos 1 y 2).

Estructura esperada, fuera del control de versiones:

    datos/entrenamiento/ortofotos/zona_a.tif   imagen aérea en color
    datos/entrenamiento/mascaras/zona_a.tif    máscara de `etiquetas_osm.py`
    datos/validacion/...                       misma estructura

Cada lectura toma un recorte aleatorio de 512 × 512 y aplica aumentos: giros,
volteos y variaciones de brillo y contraste. La validación no aplica aumentos.
"""
import random  # aumentos de datos, no criptografía: PyTorch da una semilla distinta por proceso de carga
from pathlib import Path

import numpy as np
import rasterio
import torch
from rasterio.windows import Window
from torch.utils.data import Dataset

LADO = 512
MEDIA_IMAGENET = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
DESVIACION_IMAGENET = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)


def normalizar(imagen_uint8):
    """De (3, alto, ancho) en enteros de 0 a 255 a tensor normalizado."""
    return (torch.from_numpy(imagen_uint8).float() / 255 - MEDIA_IMAGENET) / DESVIACION_IMAGENET


def pares(directorio):
    ortofotos = sorted((Path(directorio) / "ortofotos").glob("*.tif"))
    resultado = [(o, Path(directorio) / "mascaras" / o.name) for o in ortofotos]
    faltan = [m for _, m in resultado if not m.is_file()]
    if faltan:
        raise FileNotFoundError(f"Faltan máscaras, por ejemplo {faltan[0]}")
    return resultado


class RecortesEdificios(Dataset):
    def __init__(self, directorio, recortes_por_imagen=64, aumentar=True):
        self.pares = pares(directorio)
        if not self.pares:
            raise FileNotFoundError(f"No hay ortofotos en {directorio}")
        self.recortes_por_imagen = recortes_por_imagen
        self.aumentar = aumentar

    def __len__(self):
        return len(self.pares) * self.recortes_por_imagen

    def _leer(self, indice):
        ruta_imagen, ruta_mascara = self.pares[indice // self.recortes_por_imagen]
        with rasterio.open(ruta_imagen) as imagen, rasterio.open(ruta_mascara) as mascara:
            if self.aumentar:
                fila = random.randint(0, max(0, imagen.height - LADO))  # nosec B311
                columna = random.randint(0, max(0, imagen.width - LADO))  # nosec B311
            else:  # validación: recortes fijos en cuadrícula, para que la métrica sea comparable
                columnas = max(1, imagen.width // LADO)
                posicion = indice % self.recortes_por_imagen
                fila = min((posicion // columnas) * LADO, max(0, imagen.height - LADO))
                columna = (posicion % columnas) * LADO
            ventana = Window(columna, fila, LADO, LADO)
            pixeles = imagen.read((1, 2, 3), window=ventana, boundless=True, fill_value=0)
            etiquetas = mascara.read(1, window=ventana, boundless=True, fill_value=255)
        return pixeles.astype(np.uint8), etiquetas.astype(np.int64)

    def __getitem__(self, indice):
        pixeles, etiquetas = self._leer(indice)
        imagen, mascara = normalizar(pixeles), torch.from_numpy(etiquetas)
        if self.aumentar:
            giros = random.randint(0, 3)  # nosec B311
            imagen, mascara = torch.rot90(imagen, giros, (1, 2)), torch.rot90(mascara, giros, (0, 1))
            if random.random() < 0.5:  # nosec B311
                imagen, mascara = imagen.flip(2), mascara.flip(1)
            brillo, contraste = random.uniform(-0.2, 0.2), random.uniform(0.8, 1.2)  # nosec B311
            imagen = imagen * contraste + brillo
        return imagen.contiguous(), mascara.contiguous()
