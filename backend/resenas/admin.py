from django.contrib import admin

from resenas.models import Resena


@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ["puntuacion", "creada"]
    readonly_fields = ["id", "autor", "texto", "puntuacion", "creada"]
