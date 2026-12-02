"""Vistas de tiendas. Solo reciben, validan con serializadores y llaman a servicios."""
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from cuentas.permisos import EsModerador
from mapas import services
from mapas.models import Tienda
from mapas.serializers import (
    AreaSerializer,
    DecisionModeracionSerializer,
    ReporteSerializer,
    TiendaDetalleSerializer,
    TiendaModeracionSerializer,
    TiendaPublicaSerializer,
)

ERRORES_UBICACION = {
    services.FueraDeCobertura: "El servicio cubre solo España.",
    services.DireccionNoEncontrada: "No se encontró la dirección en España.",
}


def respuesta_error_ubicacion(error):
    return Response({"detalle": ERRORES_UBICACION[type(error)]}, status=status.HTTP_400_BAD_REQUEST)


class TiendasVista(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        area = AreaSerializer(data=request.query_params)
        area.is_valid(raise_exception=True)
        tiendas = services.tiendas_aprobadas_en_area(**area.validated_data)
        return Response({"tiendas": TiendaPublicaSerializer(tiendas, many=True).data})


class TiendaDetalleVista(APIView):
    permission_classes = [AllowAny]

    def get(self, request, id):
        tienda = services.tienda_aprobada(id)
        contexto = {"poligono": services.poligono_de(tienda)}
        return Response(TiendaDetalleSerializer(tienda, context=contexto).data)


class ReportesVista(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "reportes"

    def post(self, request):
        datos = ReporteSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        try:
            tienda = services.crear_tienda_pendiente(
                datos.validated_data, Tienda.Origen.USUARIO, Tienda.Tipo.EXISTENCIAS, usuario=request.user
            )
        except tuple(ERRORES_UBICACION) as error:
            return respuesta_error_ubicacion(error)
        return Response({"id": tienda.id, "estado": tienda.estado}, status=status.HTTP_201_CREATED)


class ModeracionVista(APIView):
    permission_classes = [EsModerador]

    def get(self, request):
        return Response({"pendientes": TiendaModeracionSerializer(services.tiendas_pendientes()[:100], many=True).data})

    def post(self, request):
        decision = DecisionModeracionSerializer(data=request.data)
        decision.is_valid(raise_exception=True)
        datos = decision.validated_data
        try:
            tienda = services.moderar(
                datos["id"], datos["decision"] == "aprobar", request.user, datos.get("latitud"), datos.get("longitud")
            )
        except tuple(ERRORES_UBICACION) as error:
            return respuesta_error_ubicacion(error)
        return Response({"id": tienda.id, "estado": tienda.estado})
