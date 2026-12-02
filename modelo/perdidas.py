"""Función de pérdida y métrica (`AGENTS.md`, apartado 9.2).

1. Entropía cruzada: castiga cada píxel mal clasificado.
2. Pérdida Dice: mide el solape por clase. Compensa que los edificios y bordes
   ocupen mucha menos área que el fondo.
3. Intersección sobre unión por clase: métrica de validación.

El valor 255 en una máscara marca píxeles sin etiqueta y se ignora.
"""
import torch
from torch import nn
from torch.nn import functional as F

IGNORAR = 255


class EntropiaMasDice(nn.Module):
    def __init__(self, num_clases, peso_dice=1.0, suavizado=1.0):
        super().__init__()
        self.num_clases, self.peso_dice, self.suavizado = num_clases, peso_dice, suavizado

    def forward(self, logits, objetivo):
        entropia = F.cross_entropy(logits, objetivo, ignore_index=IGNORAR)
        validos = (objetivo != IGNORAR).unsqueeze(1).float()
        probabilidades = logits.float().softmax(dim=1) * validos
        uno_caliente = F.one_hot(objetivo.clamp(max=self.num_clases - 1), self.num_clases)
        uno_caliente = uno_caliente.permute(0, 3, 1, 2).float() * validos
        interseccion = (probabilidades * uno_caliente).sum(dim=(0, 2, 3))
        total = probabilidades.sum(dim=(0, 2, 3)) + uno_caliente.sum(dim=(0, 2, 3))
        dice = 1 - ((2 * interseccion + self.suavizado) / (total + self.suavizado)).mean()
        return entropia + self.peso_dice * dice


@torch.no_grad()
def interseccion_sobre_union(prediccion, objetivo, num_clases):
    """Devuelve un tensor con una cifra por clase; NaN si la clase no aparece."""
    validos = objetivo != IGNORAR
    resultados = []
    for clase in range(num_clases):
        p, o = (prediccion == clase) & validos, (objetivo == clase) & validos
        union = (p | o).sum()
        resultados.append((p & o).sum() / union if union > 0 else torch.tensor(float("nan"), device=prediccion.device))
    return torch.stack(resultados).float()
