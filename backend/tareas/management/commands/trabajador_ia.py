"""Único proceso que ejecuta modelos. Toma las tareas de una en una."""
import time

from django.core.management.base import BaseCommand

from tareas import services

ESPERA_SIN_TAREAS = 5


class Command(BaseCommand):
    help = "Ejecuta las tareas de inteligencia artificial pendientes, de una en una."

    def add_arguments(self, parser):
        parser.add_argument("--una-vez", action="store_true", help="Procesa una tarea como máximo y termina.")

    def handle(self, *args, **opciones):
        while True:
            tarea = services.tomar_siguiente()
            if tarea is not None:
                services.ejecutar(tarea)
                self.stdout.write(f"Tarea {tarea.id}: {tarea.estado}")
            if opciones["una_vez"]:
                return
            if tarea is None:
                time.sleep(ESPERA_SIN_TAREAS)
