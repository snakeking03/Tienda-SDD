"""Integridad de los pesos (`AGENTS.md`, apartado 8.5, riesgo A08).

1. Al guardar: se calcula la huella SHA-256 y se escribe junto al archivo.
2. Al cargar: la huella esperada la aporta el propietario por variable de
   entorno, no el archivo de al lado, porque quien cambie los pesos también
   podría cambiar ese archivo. Después se carga con `weights_only=True`, que
   impide ejecutar código escondido en el archivo.
"""
import hashlib
import hmac
from pathlib import Path

import torch


class HuellaNoValida(RuntimeError):
    pass


def calcular_huella(ruta):
    resumen = hashlib.sha256()
    with open(ruta, "rb") as archivo:
        for bloque in iter(lambda: archivo.read(1024 * 1024), b""):
            resumen.update(bloque)
    return resumen.hexdigest()


def guardar_con_huella(estado, ruta):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    torch.save(estado, ruta)
    huella = calcular_huella(ruta)
    ruta.with_suffix(".sha256").write_text(f"{huella}  {ruta.name}\n", encoding="utf-8")
    return huella


def cargar_verificado(ruta, huella_esperada, dispositivo="cpu"):
    if not huella_esperada:
        raise HuellaNoValida("Falta la huella esperada de los pesos.")
    if not hmac.compare_digest(calcular_huella(ruta), huella_esperada.strip().lower()):
        raise HuellaNoValida("La huella de los pesos no coincide.")
    return torch.load(ruta, map_location=dispositivo, weights_only=True)
