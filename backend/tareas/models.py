"""Cola de trabajos de inteligencia artificial guardada en MySQL."""
import uuid

from django.db import models


class Tarea(models.Model):
    class Tipo(models.TextChoices):
        SEGMENTAR_ZONA = "segmentar_zona"
        ANALIZAR_RESENAS = "analizar_resenas"

    class Estado(models.TextChoices):
        PENDIENTE = "pendiente"
        EN_CURSO = "en_curso"
        TERMINADA = "terminada"
        FALLIDA = "fallida"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    parametros = models.JSONField(default=dict, blank=True)
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PENDIENTE, db_index=True)
    resultado = models.JSONField(default=dict, blank=True)
    error = models.CharField(max_length=200, blank=True)
    creada = models.DateTimeField(auto_now_add=True)
    iniciada = models.DateTimeField(null=True, blank=True)
    terminada = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["creada"]

    def __str__(self):
        return f"{self.tipo} ({self.estado})"
