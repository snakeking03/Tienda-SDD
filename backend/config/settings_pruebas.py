"""Configuración para las pruebas: SQLite en memoria y sin servicios externos.

MongoDB, Nominatim y openMercantil se sustituyen por dobles en cada prueba.
"""
import os

os.environ.setdefault("DJANGO_SECRET_KEY", "clave-solo-para-pruebas")
os.environ.setdefault("DJANGO_ADMIN_URL", "panel-pruebas/")
os.environ.setdefault("MYSQL_CONTRASENA", "sin-uso")

from config.settings import *  # noqa: E402,F401,F403

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # solo acelera las pruebas
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
