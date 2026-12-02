"""Validación de entrada y forma de salida de las tiendas.

Todos los serializadores declaran sus campos uno a uno, para evitar la
asignación masiva de campos como `estado` o `confianza`.
"""
from django.utils import timezone
from rest_framework import serializers

from mapas.models import Tienda

ATRIBUCION_MERCANTIL = (
    "Basado en datos de la Agencia Estatal Boletín Oficial del Estado, a través de openMercantil. "
    "No es una fuente oficial."
)
AMPLITUD_MAXIMA_GRADOS = 2.0


class AreaSerializer(serializers.Serializer):
    """Rectángulo visible del mapa. Se acota para evitar consultas enormes."""

    sur = serializers.FloatField(min_value=-90, max_value=90)
    oeste = serializers.FloatField(min_value=-180, max_value=180)
    norte = serializers.FloatField(min_value=-90, max_value=90)
    este = serializers.FloatField(min_value=-180, max_value=180)

    def validate(self, datos):
        if datos["norte"] <= datos["sur"] or datos["este"] <= datos["oeste"]:
            raise serializers.ValidationError("El área no es válida.")
        if (
            datos["norte"] - datos["sur"] > AMPLITUD_MAXIMA_GRADOS
            or datos["este"] - datos["oeste"] > AMPLITUD_MAXIMA_GRADOS
        ):
            raise serializers.ValidationError("El área es demasiado grande; acerca el mapa.")
        return datos


class TiendaPublicaSerializer(serializers.ModelSerializer):
    atribucion = serializers.SerializerMethodField()

    class Meta:
        model = Tienda
        fields = [
            "id",
            "nombre",
            "direccion",
            "latitud",
            "longitud",
            "confianza",
            "tipo_liquidacion",
            "fecha_fin",
            "enlace_evidencia",
            "atribucion",
        ]
        read_only_fields = fields

    def get_atribucion(self, tienda):
        return ATRIBUCION_MERCANTIL if tienda.origen == Tienda.Origen.MERCANTIL else ""


class TiendaDetalleSerializer(TiendaPublicaSerializer):
    poligono = serializers.SerializerMethodField()

    class Meta(TiendaPublicaSerializer.Meta):
        fields = [*TiendaPublicaSerializer.Meta.fields, "poligono"]
        read_only_fields = fields

    def get_poligono(self, tienda):
        return self.context.get("poligono")


class ReporteSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=150)
    direccion = serializers.CharField(max_length=250)
    fecha_fin = serializers.DateField(required=False, allow_null=True)
    enlace_evidencia = serializers.URLField(max_length=500, required=False, allow_blank=True)

    def validate_fecha_fin(self, valor):
        if valor and valor < timezone.localdate():
            raise serializers.ValidationError("La fecha de fin ya ha pasado.")
        return valor

    def validate_enlace_evidencia(self, valor):
        if valor and not valor.startswith("https://"):
            raise serializers.ValidationError("El enlace debe empezar por https://.")
        return valor


class TiendaModeracionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tienda
        fields = [
            "id",
            "nombre",
            "direccion",
            "latitud",
            "longitud",
            "confianza",
            "tipo_liquidacion",
            "origen",
            "fecha_fin",
            "enlace_evidencia",
            "cif",
            "datos_mercantiles",
            "creada",
        ]
        read_only_fields = fields


class DecisionModeracionSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    decision = serializers.ChoiceField(choices=["aprobar", "rechazar"])
    latitud = serializers.FloatField(min_value=-90, max_value=90, required=False)
    longitud = serializers.FloatField(min_value=-180, max_value=180, required=False)

    def validate(self, datos):
        if ("latitud" in datos) != ("longitud" in datos):
            raise serializers.ValidationError("Latitud y longitud van juntas.")
        return datos
