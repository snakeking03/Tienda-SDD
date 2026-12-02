"""El dispositivo debe ser CUDA. La prueba falla, no se omite, si cae en procesador."""
import torch

from modelo.entrenar import dispositivo_cuda


def test_device_es_cuda():
    device = dispositivo_cuda()
    assert device.type == "cuda"
    assert torch.zeros(1, device=device).device.type == "cuda"
