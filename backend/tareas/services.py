"""Reglas de la cola de tareas.

Componentes:
1. `tomar_siguiente`: reserva la tarea pendiente más antigua sin que otro
   proceso pueda tomarla a la vez.
2. `ejecutar`: valida parámetros y llama al modelo o al agente. Ambos toman el
   bloqueo de ejecución exclusiva por dentro (`modelo/ejecucion_exclusiva.py`).
3. Errores: al guardar, el mensaje es genérico; el detalle va al registro.

Los paquetes `modelo` y `marketing` se importan solo al ejecutar, para que el
servidor web no cargue PyTorch ni LangChain.
"""
import logging
import re

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from tareas.models import Tarea

registro = logging.getLogger(__name__)
_PATRON_ORTOFOTO = re.compile(r"[\w-]{1,100}\.tif")


class ParametrosNoValidos(Exception):
    pass


def tomar_siguiente():
    with transaction.atomic():
        tarea = (
            Tarea.objects.select_for_update(skip_locked=True)
            .filter(estado=Tarea.Estado.PENDIENTE)
            .order_by("creada")
            .first()
        )
        if tarea is None:
            return None
        tarea.estado = Tarea.Estado.EN_CURSO
        tarea.iniciada = timezone.now()
        tarea.save(update_fields=["estado", "iniciada"])
        return tarea


def ruta_ortofoto(parametros):
    """Solo acepta un nombre de archivo dentro del directorio de ortofotos."""
    nombre = parametros.get("ortofoto")
    if not isinstance(nombre, str) or not _PATRON_ORTOFOTO.fullmatch(nombre):
        raise ParametrosNoValidos
    ruta = (settings.DIRECTORIO_ORTOFOTOS / nombre).resolve()
    if ruta.parent != settings.DIRECTORIO_ORTOFOTOS.resolve() or not ruta.is_file():
        raise ParametrosNoValidos
    return ruta


def _segmentar_zona(tarea):
    from mapas import repositorio_mongo
    from modelo.inferir import segmentar_ortofoto

    ruta = ruta_ortofoto(tarea.parametros)
    edificios = segmentar_ortofoto(ruta, settings.PESOS_MODELO, settings.HUELLA_PESOS_MODELO)
    repositorio_mongo.guardar_edificios(edificios, zona=ruta.stem)
    return {"edificios": len(edificios)}


def _analizar_resenas(tarea):
    from marketing.analisis_resenas import analizar_y_guardar
    from resenas.services import textos_anonimos

    return {"categorias": analizar_y_guardar(textos_anonimos())}


EJECUTORES = {
    Tarea.Tipo.SEGMENTAR_ZONA: _segmentar_zona,
    Tarea.Tipo.ANALIZAR_RESENAS: _analizar_resenas,
}


def ejecutar(tarea):
    try:
        tarea.resultado = EJECUTORES[tarea.tipo](tarea)
        tarea.estado = Tarea.Estado.TERMINADA
    except ParametrosNoValidos:
        tarea.estado, tarea.error = Tarea.Estado.FALLIDA, "Parámetros no válidos."
    except Exception:
        registro.exception("La tarea %s falló", tarea.id)
        tarea.estado, tarea.error = Tarea.Estado.FALLIDA, "Error interno; revisa el registro del trabajador."
    tarea.terminada = timezone.now()
    tarea.save(update_fields=["resultado", "estado", "error", "terminada"])
    return tarea
