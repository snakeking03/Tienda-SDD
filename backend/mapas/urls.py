from django.urls import path

from mapas import views

urlpatterns = [
    path("tiendas/<uuid:id>/", views.TiendaDetalleVista.as_view(), name="tienda_detalle"),
    path("tiendas/", views.TiendasVista.as_view(), name="tiendas"),
    path("reportes/", views.ReportesVista.as_view(), name="reportes"),
    path("moderacion/", views.ModeracionVista.as_view(), name="moderacion"),
]
