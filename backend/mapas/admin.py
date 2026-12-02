"""Panel de moderación. Las acciones usan `services.moderar`, igual que la interfaz web."""
from django.contrib import admin, messages

from mapas import services
from mapas.models import Tienda


@admin.register(Tienda)
class TiendaAdmin(admin.ModelAdmin):
    list_display = ["nombre", "estado", "tipo_liquidacion", "origen", "confianza", "creada"]
    list_filter = ["estado", "tipo_liquidacion", "origen"]
    search_fields = ["nombre", "cif"]
    readonly_fields = [
        "id",
        "estado",
        "confianza",
        "edificio_id",
        "origen",
        "creada_por",
        "creada",
        "actualizada",
        "moderada_por",
        "moderada_en",
        "datos_mercantiles",
    ]
    actions = ["aprobar", "rechazar"]

    def _moderar(self, request, consulta, aprobar):
        hechas, fallidas = 0, 0
        for tienda in consulta.filter(estado=Tienda.Estado.PENDIENTE):
            try:
                services.moderar(tienda.id, aprobar, request.user)
                hechas += 1
            except services.DireccionNoEncontrada:
                fallidas += 1
        self.message_user(request, f"Moderadas: {hechas}.", messages.SUCCESS)
        if fallidas:
            self.message_user(request, f"Sin coordenadas, no se pueden aprobar: {fallidas}.", messages.WARNING)

    @admin.action(description="Aprobar las tiendas pendientes seleccionadas")
    def aprobar(self, request, consulta):
        self._moderar(request, consulta, True)

    @admin.action(description="Rechazar las tiendas pendientes seleccionadas")
    def rechazar(self, request, consulta):
        self._moderar(request, consulta, False)
