"""El entrenamiento es correcto si aprende un lote pequeño y si guardar y cargar no cambia nada."""
import torch

from modelo.arquitectura import NUM_CLASES, DeepLabV3PlusLigero
from modelo.ejecucion_exclusiva import ejecucion_exclusiva
from modelo.entrenar import dispositivo_cuda, un_paso
from modelo.huella import cargar_verificado, guardar_con_huella
from modelo.perdidas import EntropiaMasDice

PASOS = 40


def lote_sintetico(dispositivo):
    """Cuadrados claros (edificio) con un marco (borde) sobre fondo oscuro."""
    torch.manual_seed(0)
    imagenes = torch.full((4, 3, 128, 128), -1.0, device=dispositivo)
    mascaras = torch.zeros((4, 128, 128), dtype=torch.long, device=dispositivo)
    imagenes[:, :, 32:96, 32:96] = 1.0
    mascaras[:, 32:96, 32:96] = 1
    mascaras[:, 32:96, 32:34] = mascaras[:, 32:96, 94:96] = 2
    mascaras[:, 32:34, 32:96] = mascaras[:, 94:96, 32:96] = 2
    return imagenes, mascaras


def test_la_perdida_baja_al_sobreajustar_un_lote():
    with ejecucion_exclusiva("prueba_entrenamiento", esperar=False):
        dispositivo = dispositivo_cuda()
        modelo = DeepLabV3PlusLigero().to(dispositivo).train()
        perdida = EntropiaMasDice(NUM_CLASES)
        optimizador = torch.optim.AdamW(modelo.parameters(), lr=1e-3)
        escalador = torch.amp.GradScaler("cuda")
        imagenes, mascaras = lote_sintetico(dispositivo)
        valores = [un_paso(modelo, imagenes, mascaras, perdida, optimizador, escalador) for _ in range(PASOS)]
    assert valores[-1] < valores[0] * 0.5


def test_guardar_y_cargar_da_el_mismo_resultado(tmp_path):
    with ejecucion_exclusiva("prueba_guardado", esperar=False):
        dispositivo = dispositivo_cuda()
        modelo = DeepLabV3PlusLigero().to(dispositivo).eval()
        entrada = torch.randn(1, 3, 128, 128, device=dispositivo)
        ruta = tmp_path / "pesos.pt"
        huella = guardar_con_huella(modelo.state_dict(), ruta)
        copia = DeepLabV3PlusLigero().to(dispositivo).eval()
        copia.load_state_dict(cargar_verificado(ruta, huella, dispositivo))
        with torch.no_grad():
            assert torch.equal(modelo(entrada), copia(entrada))
