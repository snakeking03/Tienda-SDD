"""Consulta diaria a openMercantil. Se programa una vez al día, por ejemplo con cron."""
from datetime import date, timedelta

from django.core.management.base import BaseCommand, CommandError

from mapas import openmercantil


class Command(BaseCommand):
    help = "Crea tiendas pendientes a partir de empresas en liquidación publicadas en el boletín mercantil."

    def add_arguments(self, parser):
        parser.add_argument("--fecha", help="Día publicado, con formato AAAA-MM-DD. Por defecto, ayer.")

    def handle(self, *args, **opciones):
        try:
            fecha = date.fromisoformat(opciones["fecha"]) if opciones["fecha"] else date.today() - timedelta(days=1)
        except ValueError as error:
            raise CommandError("La fecha debe tener formato AAAA-MM-DD.") from error
        resultado = openmercantil.procesar_dia(fecha)
        self.stdout.write(
            f"Creadas: {resultado['creadas']}. Retiradas: {resultado['retiradas']}. "
            f"Descartadas: {resultado['descartadas']}. Presupuesto agotado: {resultado['sin_presupuesto']}."
        )
