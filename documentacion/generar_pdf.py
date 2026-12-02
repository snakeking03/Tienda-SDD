"""Genera `componentes.pdf`: componentes del código y sus relaciones.

Uso, desde la raíz del proyecto:
    python documentacion/generar_pdf.py

Necesita WeasyPrint. El contenido está aquí, como datos, para regenerar el PDF
cuando cambie la arquitectura.
"""
from html import escape
from pathlib import Path

from weasyprint import HTML

SALIDA = Path(__file__).with_name("componentes.pdf")

COMPONENTES = {
    "Interfaz (frontend/)": [
        ("app/rutas.jsx", "Tabla de rutas. Cada ruta apunta a una carpeta con su page.jsx."),
        ("app/layout.jsx", "Estructura común: sesión compartida, barra de navegación negra y pie legal."),
        ("app/mapa/page.jsx", "Mapa dinámico. Espera a que el mapa deje de moverse y muestra la barra de aviso."),
        ("hooks/useTiendasArea.js", "Sondeo de tiendas del área visible cada 15 segundos."),
        ("components/MapaTiendas.jsx", "Mapa base de Google limitado al rectángulo de España."),
        ("lib/api.js", "Único punto de llamadas al servidor. Guarda en memoria el token contra falsificación."),
    ],
    "Servidor (backend/)": [
        ("config/settings.py", "Entorno, arranque seguro, cabeceras, cookies, Argon2 y denegación por defecto."),
        ("cuentas", "Sesión con límite de intentos y permiso de moderador."),
        ("mapas/services.py", "Geocodifica, comprueba España, ajusta al edificio, calcula la confianza y modera."),
        ("mapas/repositorio_mongo.py", "Único acceso a MongoDB: contorno de España y edificios."),
        ("mapas/geocodificacion.py", "Nominatim limitado a España, una petición por segundo."),
        ("mapas/openmercantil.py", "Empresas en liquidación: filtro de actos, comercio al por menor y sin personas."),
        ("resenas", "Reseñas de la aplicación, sin autor en la salida pública."),
        ("tareas", "Cola en MySQL y trabajador único que llama al modelo y al agente."),
    ],
    "Modelo (modelo/)": [
        ("arquitectura.py", "DeepLabV3+ ligero: MobileNetV3-Large, ASPP con tasas 6, 12 y 18, 3 clases."),
        ("perdidas.py", "Entropía cruzada más Dice; intersección sobre unión por clase."),
        ("datos.py", "Recortes de 512 por 512 con aumentos."),
        ("etiquetas_osm.py", "Máscaras de fondo, edificio y borde desde OpenStreetMap."),
        ("entrenar.py", "Precisión mixta, AdamW y mejor punto de control con huella."),
        ("inferir.py", "Recortes solapados, clase más probable y polígonos geográficos."),
        ("huella.py", "Huella SHA-256 y carga con weights_only=True."),
        ("ejecucion_exclusiva.py", "Bloqueo del sistema operativo: un solo modelo a la vez."),
    ],
    "Agente y marketing (marketing/)": [
        ("modelo_lenguaje.py", "Ollama solo en local, salida validada y texto externo tratado como datos."),
        ("agente_competidores.py", "SearXNG, descarga respetando robots.txt, clasificación y competidores.md."),
        ("analisis_resenas.py", "Anonimiza, agrupa en categorías y descarta copias literales."),
    ],
    "Datos e infraestructura": [
        ("MySQL 8.4", "Usuarios, tiendas, reseñas y tareas."),
        ("MongoDB 8.0", "Contorno de España y polígonos de edificios."),
        ("Docker Compose", "MySQL, MongoDB, Ollama, SearXNG y n8n opcional, solo en 127.0.0.1."),
    ],
}

RELACIONES = [
    "React pide a Django las tiendas aprobadas del área visible. Nunca habla con el modelo.",
    "Django valida cada petición con serializadores y aplica las reglas en services.py.",
    "services.py geocodifica con Nominatim y comprueba en MongoDB que el punto esté en España.",
    "services.py busca en MongoDB el edificio más cercano a menos de 30 metros y ajusta el punto.",
    "Reportes, agente y openMercantil crean tiendas pendientes. Solo un moderador las publica.",
    "El comando diario de openMercantil gasta como máximo 181 de las 200 peticiones gratuitas.",
    "Un administrador crea tareas en MySQL; el trabajador único las toma de una en una.",
    "El trabajador llama a inferir.py, que guarda polígonos de edificios en MongoDB.",
    "El trabajador llama a analisis_resenas.py con reseñas sin autor, que escribe las mejoras.",
    "Entrenamiento, inferencia, agente y análisis de reseñas toman el mismo bloqueo exclusivo.",
    "inferir.py solo carga pesos cuya huella coincide con la que aporta el propietario.",
]

ESTILO = """
@page { size: A4; margin: 2cm; @bottom-center { content: counter(page); font-size: 9pt; color: #666; } }
body { font-family: sans-serif; font-size: 10.5pt; line-height: 1.45; color: #111; }
h1 { font-size: 22pt; margin-bottom: 0; } h2 { font-size: 14pt; margin-top: 1.4em; border-bottom: 1px solid #ccc; }
.subtitulo { color: #555; margin-top: 4px; } code { font-family: monospace; background: #f2f2f2; padding: 0 3px; }
li { margin-bottom: 4px; }
"""


def lista_componentes(elementos):
    return "".join(f"<li><code>{escape(n)}</code>: {escape(d)}</li>" for n, d in elementos)


def generar():
    secciones = "".join(
        f"<h2>{escape(titulo)}</h2><ol>{lista_componentes(elementos)}</ol>" for titulo, elementos in COMPONENTES.items()
    )
    relaciones = "".join(f"<li>{escape(r)}</li>" for r in RELACIONES)
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{ESTILO}</style></head><body>
<h1>Tiendas en liquidación</h1>
<p class="subtitulo">Componentes del código y sus relaciones. Detalle completo en AGENTS.md.</p>
{secciones}
<h2>Relaciones entre componentes</h2><ol>{relaciones}</ol>
</body></html>"""
    HTML(string=html).write_pdf(SALIDA)
    return SALIDA


if __name__ == "__main__":
    print(f"PDF generado: {generar()}")
