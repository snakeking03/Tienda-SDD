"""Parámetros del modelo (`AGENTS.md`, apartados 9.1 y 16)."""
import torch

from modelo.arquitectura import NUM_CLASES, DeepLabV3PlusLigero, contar_parametros
from modelo.entrenar import dispositivo_cuda

LIMITE_PARAMETROS = 10_000_000


def test_numero_de_parametros_dentro_del_limite():
    assert contar_parametros(DeepLabV3PlusLigero()) < LIMITE_PARAMETROS


def test_tasas_de_dilatacion():
    modelo = DeepLabV3PlusLigero()
    assert modelo.aspp.tasas == (6, 12, 18)
    dilataciones = [rama[0].dilation[0] for rama in modelo.aspp.ramas[1:4]]
    assert dilataciones == [6, 12, 18]


def test_tres_clases():
    assert NUM_CLASES == 3
    assert DeepLabV3PlusLigero().clasificador.out_channels == 3


def test_paso_de_salida_16_y_forma_de_salida():
    dispositivo = dispositivo_cuda()
    modelo = DeepLabV3PlusLigero().to(dispositivo).eval()
    imagen = torch.randn(2, 3, 512, 512, device=dispositivo)
    with torch.no_grad():
        assert modelo.nivel_alto(modelo.nivel_bajo(imagen)).shape[-2:] == (32, 32)
        assert modelo.nivel_bajo(imagen).shape[-2:] == (128, 128)
        assert modelo(imagen).shape == (2, 3, 512, 512)
