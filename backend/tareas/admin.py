from django.contrib import admin

from tareas.models import Tarea


@admin.register(Tarea)
class TareaAdmin(admin.ModelAdmin):
    """Las tareas se crean desde aquí: el navegador del público nunca las crea."""

    list_display = ["tipo", "estado", "creada", "terminada"]
    list_filter = ["tipo", "estado"]
    readonly_fields = ["id", "estado", "resultado", "error", "creada", "iniciada", "terminada"]
