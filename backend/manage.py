#!/usr/bin/env python
"""Punto de entrada de los comandos de Django.

La raíz del proyecto se añade a la ruta de importación para que el trabajador
de inteligencia artificial pueda usar los paquetes `modelo` y `marketing`, que
viven fuera de `backend/`.
"""
import os
import sys
from pathlib import Path


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
