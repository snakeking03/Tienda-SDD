"""Bucle de entrenamiento (`AGENTS.md`, apartado 9.2).

Pasos por lote:
1. Cargar recortes con aumentos (`datos.py`).
2. Predecir con precisión mixta: los cálculos van en 16 bits donde es seguro,
   lo que reduce la memoria gráfica. `GradScaler` evita que los gradientes
   pequeños se queden en cero al usar 16 bits.
3. Calcular entropía cruzada más Dice (`perdidas.py`).
4. Actualizar pesos con AdamW, que separa el decaimiento de pesos del paso.

Al final de cada época se valida con intersección sobre unión por clase y se
guarda el mejor punto de control con su huella (`huella.py`). Todo ocurre
dentro de la ejecución exclusiva. No se entrena en procesador: sin tarjeta
gráfica con CUDA, se detiene con un error.

Uso:
    python -m modelo.entrenar --datos datos --epocas 40
"""
import argparse
import math
from pathlib import Path

import torch
from torch.utils.data import DataLoader

from modelo.arquitectura import CLASES, NUM_CLASES, DeepLabV3PlusLigero
from modelo.datos import RecortesEdificios
from modelo.ejecucion_exclusiva import ejecucion_exclusiva
from modelo.huella import guardar_con_huella
from modelo.perdidas import EntropiaMasDice, interseccion_sobre_union


def dispositivo_cuda():
    if not torch.cuda.is_available():
        raise RuntimeError("No hay CUDA disponible. El entrenamiento no se ejecuta en procesador.")
    return torch.device("cuda")


def un_paso(modelo, imagenes, mascaras, perdida, optimizador, escalador):
    """Un paso de entrenamiento. Devuelve la pérdida como número."""
    optimizador.zero_grad(set_to_none=True)
    with torch.autocast(device_type="cuda", dtype=torch.float16):
        valor = perdida(modelo(imagenes), mascaras)
    escalador.scale(valor).backward()
    escalador.step(optimizador)
    escalador.update()
    return valor.item()


@torch.no_grad()
def validar(modelo, cargador, dispositivo):
    modelo.eval()
    acumulado, lotes = torch.zeros(NUM_CLASES, device=dispositivo), torch.zeros(NUM_CLASES, device=dispositivo)
    for imagenes, mascaras in cargador:
        imagenes, mascaras = imagenes.to(dispositivo), mascaras.to(dispositivo)
        with torch.autocast(device_type="cuda", dtype=torch.float16):
            prediccion = modelo(imagenes).argmax(dim=1)
        iou = interseccion_sobre_union(prediccion, mascaras, NUM_CLASES)
        presentes = ~torch.isnan(iou)
        acumulado[presentes] += iou[presentes]
        lotes[presentes] += 1
    modelo.train()
    return (acumulado / lotes.clamp(min=1)).tolist()


def entrenar(directorio_datos, salida, epocas, tamano_lote, tasa_aprendizaje, pesos_imagenet):
    dispositivo = dispositivo_cuda()
    entrenamiento = RecortesEdificios(Path(directorio_datos) / "entrenamiento", aumentar=True)
    validacion = RecortesEdificios(Path(directorio_datos) / "validacion", recortes_por_imagen=16, aumentar=False)
    cargador = DataLoader(entrenamiento, batch_size=tamano_lote, shuffle=True, num_workers=4, pin_memory=True, drop_last=True)
    cargador_validacion = DataLoader(validacion, batch_size=tamano_lote, num_workers=2)

    modelo = DeepLabV3PlusLigero(pesos_imagenet=pesos_imagenet).to(dispositivo)
    perdida = EntropiaMasDice(NUM_CLASES)
    optimizador = torch.optim.AdamW(modelo.parameters(), lr=tasa_aprendizaje, weight_decay=1e-4)
    planificador = torch.optim.lr_scheduler.CosineAnnealingLR(optimizador, T_max=epocas)
    escalador = torch.amp.GradScaler("cuda")
    mejor = -math.inf

    for epoca in range(1, epocas + 1):
        total = 0.0
        for imagenes, mascaras in cargador:
            imagenes = imagenes.to(dispositivo, non_blocking=True)
            mascaras = mascaras.to(dispositivo, non_blocking=True)
            total += un_paso(modelo, imagenes, mascaras, perdida, optimizador, escalador)
        planificador.step()
        iou = validar(modelo, cargador_validacion, dispositivo)
        media_edificio_borde = (iou[1] + iou[2]) / 2
        detalle = ", ".join(f"{c} {v:.3f}" for c, v in zip(CLASES, iou))
        print(f"Época {epoca}: pérdida {total / len(cargador):.4f}; intersección sobre unión: {detalle}")
        if media_edificio_borde > mejor:
            mejor = media_edificio_borde
            huella = guardar_con_huella(modelo.state_dict(), salida)
            print(f"Nuevo mejor punto de control. Huella: {huella}")
    print(f"Memoria gráfica máxima: {torch.cuda.max_memory_allocated() / 2**30:.1f} GB")


def main():
    analizador = argparse.ArgumentParser(description="Entrena DeepLabV3+ ligero con ortofotos y máscaras de OpenStreetMap.")
    analizador.add_argument("--datos", default="datos")
    analizador.add_argument("--salida", default="datos/pesos/mejor.pt")
    analizador.add_argument("--epocas", type=int, default=40)
    analizador.add_argument("--lote", type=int, default=16)
    analizador.add_argument("--tasa-aprendizaje", type=float, default=3e-4)
    analizador.add_argument("--pesos-imagenet", action="store_true", help="Parte del codificador preentrenado en ImageNet.")
    argumentos = analizador.parse_args()
    with ejecucion_exclusiva("entrenamiento"):
        entrenar(
            argumentos.datos,
            argumentos.salida,
            argumentos.epocas,
            argumentos.lote,
            argumentos.tasa_aprendizaje,
            argumentos.pesos_imagenet,
        )


if __name__ == "__main__":
    main()
