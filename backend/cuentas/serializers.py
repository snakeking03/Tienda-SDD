from rest_framework import serializers


class InicioSesionSerializer(serializers.Serializer):
    usuario = serializers.CharField(max_length=150, trim_whitespace=True)
    contrasena = serializers.CharField(max_length=128, trim_whitespace=False, write_only=True)
