from django.urls import path

from cuentas.views import SesionVista

urlpatterns = [
    path("sesion/", SesionVista.as_view(), name="sesion"),
]
