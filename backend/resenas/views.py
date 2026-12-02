from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from resenas import services
from resenas.serializers import ResenaSerializer


class ResenasVista(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]
    throttle_scope = "resenas"

    def get_throttles(self):
        if self.request.method != "POST":
            self.throttle_scope = None
        return super().get_throttles()

    def get(self, request):
        paginador = PageNumberPagination()
        pagina = paginador.paginate_queryset(services.resenas_publicas(), request, view=self)
        return paginador.get_paginated_response(ResenaSerializer(pagina, many=True).data)

    def post(self, request):
        datos = ResenaSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        resena = services.crear_resena(request.user, **datos.validated_data)
        return Response(ResenaSerializer(resena).data, status=status.HTTP_201_CREATED)
