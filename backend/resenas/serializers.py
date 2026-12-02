from rest_framework import serializers

from resenas.models import Resena


class ResenaSerializer(serializers.ModelSerializer):
    """La salida pública no incluye al autor: no expone datos personales."""

    class Meta:
        model = Resena
        fields = ["id", "texto", "puntuacion", "creada"]
        read_only_fields = ["id", "creada"]
        extra_kwargs = {"texto": {"max_length": 1000}}
