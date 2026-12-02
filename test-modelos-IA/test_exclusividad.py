"""Dos ejecuciones simultáneas no pueden coexistir. No carga ningún modelo."""
import multiprocessing
import time

import pytest

from modelo.ejecucion_exclusiva import ModeloOcupado, ejecucion_exclusiva


def _ocupar(ruta, listo, liberar):
    with ejecucion_exclusiva("proceso_a", ruta=ruta):
        listo.set()
        liberar.wait(10)


def test_segundo_proceso_no_puede_entrar(tmp_path):
    ruta = tmp_path / "bloqueo"
    listo, liberar = multiprocessing.Event(), multiprocessing.Event()
    otro = multiprocessing.Process(target=_ocupar, args=(ruta, listo, liberar))
    otro.start()
    try:
        assert listo.wait(10)
        with pytest.raises(ModeloOcupado):
            with ejecucion_exclusiva("proceso_b", esperar=False, ruta=ruta):
                pass
    finally:
        liberar.set()
        otro.join(10)


def test_espera_con_tiempo_maximo(tmp_path):
    ruta = tmp_path / "bloqueo"
    listo, liberar = multiprocessing.Event(), multiprocessing.Event()
    otro = multiprocessing.Process(target=_ocupar, args=(ruta, listo, liberar))
    otro.start()
    try:
        assert listo.wait(10)
        inicio = time.monotonic()
        with pytest.raises(ModeloOcupado):
            with ejecucion_exclusiva("proceso_b", tiempo_maximo=1, ruta=ruta):
                pass
        assert time.monotonic() - inicio >= 1
    finally:
        liberar.set()
        otro.join(10)


def test_se_libera_si_el_proceso_se_cae(tmp_path):
    ruta = tmp_path / "bloqueo"
    listo, liberar = multiprocessing.Event(), multiprocessing.Event()
    otro = multiprocessing.Process(target=_ocupar, args=(ruta, listo, liberar))
    otro.start()
    assert listo.wait(10)
    otro.kill()
    otro.join(10)
    with ejecucion_exclusiva("proceso_b", esperar=False, ruta=ruta):
        pass


def test_no_se_permite_anidar_en_el_mismo_proceso(tmp_path):
    with ejecucion_exclusiva("externo", ruta=tmp_path / "bloqueo"):
        with pytest.raises(ModeloOcupado):
            with ejecucion_exclusiva("interno", ruta=tmp_path / "bloqueo"):
                pass
