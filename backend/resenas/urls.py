from django.urls import path

from resenas.views import ResenasVista

urlpatterns = [
    path("", ResenasVista.as_view(), name="resenas"),
]
