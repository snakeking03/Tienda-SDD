"""DeepLabV3+ ligero para segmentar edificios (`AGENTS.md`, apartado 9.1).

Componentes:
1. Codificador MobileNetV3-Large con dilatación en el último bloque: deja el
   mapa de rasgos 16 veces menor que la imagen (paso de salida 16).
2. ASPP: cinco ramas en paralelo sobre los rasgos de paso 16.
   - Una convolución de 1 × 1, que mira cada punto aislado.
   - Tres convoluciones de 3 × 3 con dilatación 6, 12 y 18. La dilatación deja
     huecos entre los puntos del filtro y amplía el contexto sin más parámetros.
   - Un promedio de toda la imagen, que aporta el contexto global.
   Las ramas se concatenan y se proyectan a 128 canales.
3. Decodificador: amplía 4 veces la salida de ASPP, la une con los rasgos de
   paso 4 del codificador, que conservan detalle, y refina con dos convoluciones.
4. Clasificador: 3 clases por píxel (fondo, edificio y borde) y ampliación
   final de 4 veces hasta el tamaño de la entrada.
"""
import torch
from torch import nn
from torch.nn import functional as F
from torchvision.models import MobileNet_V3_Large_Weights, mobilenet_v3_large

TASAS_DILATACION = (6, 12, 18)
CANALES_ASPP = 128
CANALES_NIVEL_BAJO = 48
NUM_CLASES = 3
CLASES = ("fondo", "edificio", "borde")
CORTE_PASO_4 = 4  # features[:4] termina en paso 4 con 24 canales


def _conv_bn_relu(entrada, salida, nucleo=3, dilatacion=1):
    relleno = 0 if nucleo == 1 else dilatacion
    return nn.Sequential(
        nn.Conv2d(entrada, salida, nucleo, padding=relleno, dilation=dilatacion, bias=False),
        nn.BatchNorm2d(salida),
        nn.ReLU(inplace=True),
    )


class PromedioGlobal(nn.Module):
    def __init__(self, entrada, salida):
        super().__init__()
        self.reducir = nn.Sequential(nn.AdaptiveAvgPool2d(1), _conv_bn_relu(entrada, salida, nucleo=1))

    def forward(self, x):
        return F.interpolate(self.reducir(x), size=x.shape[-2:], mode="bilinear", align_corners=False)


class ASPP(nn.Module):
    def __init__(self, entrada, salida=CANALES_ASPP, tasas=TASAS_DILATACION):
        super().__init__()
        self.tasas = tuple(tasas)
        ramas = [_conv_bn_relu(entrada, salida, nucleo=1)]
        ramas += [_conv_bn_relu(entrada, salida, dilatacion=t) for t in self.tasas]
        ramas.append(PromedioGlobal(entrada, salida))
        self.ramas = nn.ModuleList(ramas)
        self.proyeccion = nn.Sequential(_conv_bn_relu(salida * len(ramas), salida, nucleo=1), nn.Dropout(0.1))

    def forward(self, x):
        return self.proyeccion(torch.cat([rama(x) for rama in self.ramas], dim=1))


class DeepLabV3PlusLigero(nn.Module):
    def __init__(self, num_clases=NUM_CLASES, pesos_imagenet=False):
        super().__init__()
        pesos = MobileNet_V3_Large_Weights.IMAGENET1K_V1 if pesos_imagenet else None
        rasgos = mobilenet_v3_large(weights=pesos, dilated=True).features
        self.nivel_bajo = rasgos[:CORTE_PASO_4]
        self.nivel_alto = rasgos[CORTE_PASO_4:]
        canales_bajo = self.nivel_bajo[-1].out_channels
        canales_alto = self.nivel_alto[-1].out_channels
        self.aspp = ASPP(canales_alto)
        self.reducir_bajo = _conv_bn_relu(canales_bajo, CANALES_NIVEL_BAJO, nucleo=1)
        self.decodificador = nn.Sequential(
            _conv_bn_relu(CANALES_ASPP + CANALES_NIVEL_BAJO, CANALES_ASPP),
            _conv_bn_relu(CANALES_ASPP, CANALES_ASPP),
        )
        self.clasificador = nn.Conv2d(CANALES_ASPP, num_clases, kernel_size=1)

    def forward(self, imagen):
        bajo = self.nivel_bajo(imagen)
        alto = self.aspp(self.nivel_alto(bajo))
        alto = F.interpolate(alto, size=bajo.shape[-2:], mode="bilinear", align_corners=False)
        x = self.decodificador(torch.cat([alto, self.reducir_bajo(bajo)], dim=1))
        return F.interpolate(self.clasificador(x), size=imagen.shape[-2:], mode="bilinear", align_corners=False)


def contar_parametros(modelo):
    return sum(p.numel() for p in modelo.parameters())
