"""Ejecución exclusiva de modelos locales (`AGENTS.md`, apartado 14).

Componentes:
1. Bloqueo de archivo del sistema operativo (`flock`). Es común a todos los
   procesos de la máquina y el sistema lo libera si el proceso se cae.
2. Modo de espera: `esperar=True` hace cola; `esperar=False` falla al momento.
3. Protección dentro del mismo proceso: tomar el bloqueo dos veces bloquearía
   el proceso contra sí mismo, así que se detecta y se rechaza con un error.

Entrenamiento, inferencia, agente de competidores y análisis de reseñas lo usan
siempre. No importa PyTorch: se puede usar sin cargar ningún modelo.
"""
import fcntl
import os
import threading
import time
from contextlib import contextmanager
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUTA_BLOQUEO = Path(os.environ.get("BLOQUEO_MODELOS", RAIZ / "datos" / ".bloqueo_modelos"))
_estado = threading.local()


class ModeloOcupado(RuntimeError):
    """Otro modelo local está en ejecución."""


def _tomar(descriptor, esperar, tiempo_maximo):
    if esperar and tiempo_maximo is None:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        return
    limite = time.monotonic() + (tiempo_maximo or 0)
    while True:
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return
        except BlockingIOError:
            if not esperar or time.monotonic() >= limite:
                raise ModeloOcupado("Ya hay un modelo local en ejecución.") from None
            time.sleep(0.5)


@contextmanager
def ejecucion_exclusiva(nombre, esperar=True, tiempo_maximo=None, ruta=None):
    """Bloque `with` dentro del cual solo puede ejecutarse un modelo en toda la máquina."""
    if getattr(_estado, "activo", False):
        raise ModeloOcupado("Este proceso ya ejecuta un modelo; no se permite anidar.")
    ruta = Path(ruta or RUTA_BLOQUEO)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "a+", encoding="utf-8") as archivo:
        _tomar(archivo.fileno(), esperar, tiempo_maximo)
        _estado.activo = True
        try:
            archivo.seek(0)
            archivo.truncate()
            archivo.write(f"{nombre} {os.getpid()}\n")
            archivo.flush()
            yield
        finally:
            _estado.activo = False
            fcntl.flock(archivo.fileno(), fcntl.LOCK_UN)
