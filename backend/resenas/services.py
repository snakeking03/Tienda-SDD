from resenas.models import Resena


def crear_resena(autor, texto, puntuacion):
    return Resena.objects.create(autor=autor, texto=texto, puntuacion=puntuacion)


def resenas_publicas():
    return Resena.objects.all()


def textos_anonimos(limite=500):
    """Solo texto y puntuación, sin autor ni identificador, para el agente de análisis."""
    return list(Resena.objects.values("texto", "puntuacion")[:limite])
