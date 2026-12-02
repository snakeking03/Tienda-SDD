"""Tienda: único modelo de la aplicación.

Un reporte es una tienda en estado `pendiente`; no existe un modelo aparte.
Las coordenadas pueden faltar en tiendas de origen mercantil sin dirección,
hasta que un moderador las complete.
"""
import uuid

from django.conf import settings
from django.core.validators import MaxValueValidator
from django.db import models


class Tienda(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "pendiente"
        APROBADA = "aprobada"
        RECHAZADA = "rechazada"
        RETIRADA = "retirada"

    class Origen(models.TextChoices):
        USUARIO = "usuario"
        AGENTE = "agente"
        MERCANTIL = "mercantil"

    class Tipo(models.TextChoices):
        EXISTENCIAS = "existencias"
        SOCIETARIA = "societaria"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=150)
    direccion = models.CharField(max_length=250, blank=True)
    latitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    confianza = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(100)])
    edificio_id = models.CharField(max_length=24, blank=True)
    tipo_liquidacion = models.CharField(max_length=12, choices=Tipo.choices)
    origen = models.CharField(max_length=10, choices=Origen.choices)
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PENDIENTE)
    fecha_fin = models.DateField(null=True, blank=True)
    enlace_evidencia = models.URLField(max_length=500, blank=True)
    cif = models.CharField(max_length=9, blank=True, db_index=True)
    datos_mercantiles = models.JSONField(default=dict, blank=True)
    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="tiendas_reportadas"
    )
    moderada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="tiendas_moderadas"
    )
    moderada_en = models.DateTimeField(null=True, blank=True)
    creada = models.DateTimeField(auto_now_add=True)
    actualizada = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=["estado", "latitud", "longitud"], name="tienda_estado_posicion")]
        ordering = ["-creada"]

    def __str__(self):
        return self.nombre
