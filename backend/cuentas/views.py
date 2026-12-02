from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from cuentas import services
from cuentas.serializers import InicioSesionSerializer


class SesionVista(APIView):
    """GET consulta la sesión, POST la inicia y DELETE la cierra."""

    permission_classes = [AllowAny]
    throttle_scope = "sesion"

    def get_throttles(self):
        # El límite estricto de intentos solo se aplica al inicio de sesión.
        if self.request.method != "POST":
            self.throttle_scope = None
        return super().get_throttles()

    def get(self, request):
        return Response(services.estado_sesion(request))

    def post(self, request):
        # Django REST Framework no exige el token a usuarios anónimos; aquí sí,
        # para evitar que otra web inicie sesión en nombre del usuario.
        SessionAuthentication().enforce_csrf(request)
        datos = InicioSesionSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        if not services.iniciar_sesion(request, datos.validated_data["usuario"], datos.validated_data["contrasena"]):
            return Response({"detalle": "Credenciales no válidas."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(services.estado_sesion(request))

    def delete(self, request):
        services.cerrar_sesion(request)
        return Response(services.estado_sesion(request))
