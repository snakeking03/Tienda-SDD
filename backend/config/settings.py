"""Configuración de Django.

Componentes:
1. Entorno: todos los secretos y rutas sensibles se leen de variables de entorno.
2. Arranque seguro: producción falla al arrancar si `DEBUG` es verdadero.
3. Aplicaciones: solo las cuatro del proyecto y las imprescindibles de Django.
4. Defensas: política de seguridad de contenido nativa, cookies seguras,
   Argon2 y denegación por defecto en Django REST Framework.
"""
import os
import re
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.utils.csp import CSP

BASE_DIR = Path(__file__).resolve().parent.parent
RAIZ_PROYECTO = BASE_DIR.parent


def entorno(nombre, defecto=None):
    """Lee una variable de entorno; sin valor ni defecto, detiene el arranque."""
    valor = os.environ.get(nombre, defecto)
    if valor is None:
        raise ImproperlyConfigured(f"Falta la variable de entorno {nombre}.")
    return valor


def entorno_booleano(nombre, defecto="false"):
    return entorno(nombre, defecto).strip().lower() in {"1", "true", "si", "sí"}


# 1. Entorno y arranque seguro
ENTORNO = entorno("DJANGO_ENTORNO", "desarrollo")
DEBUG = entorno_booleano("DJANGO_DEBUG")
if ENTORNO == "produccion" and DEBUG:
    raise ImproperlyConfigured("DEBUG no puede estar activo en producción.")

SECRET_KEY = entorno("DJANGO_SECRET_KEY")
ALLOWED_HOSTS = [h for h in entorno("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if h]

ADMIN_URL = entorno("DJANGO_ADMIN_URL")
if not re.fullmatch(r"[a-z0-9-]{8,64}/", ADMIN_URL):
    raise ImproperlyConfigured("DJANGO_ADMIN_URL debe tener 8 a 64 letras, números o guiones y acabar en '/'.")

# 2. Aplicaciones
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "cuentas",
    "mapas",
    "resenas",
    "tareas",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.csp",
            ],
        },
    },
]

# 3. Bases de datos: MySQL para datos privados y MongoDB para mapas
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": entorno("MYSQL_BASE", "tienda"),
        "USER": entorno("MYSQL_USUARIO", "tienda"),
        "PASSWORD": entorno("MYSQL_CONTRASENA"),
        "HOST": entorno("MYSQL_HOST", "127.0.0.1"),
        "PORT": entorno("MYSQL_PUERTO", "3306"),
        "OPTIONS": {"charset": "utf8mb4"},
        "CONN_MAX_AGE": 60,
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

MONGO_URI = entorno("MONGO_URI", "mongodb://127.0.0.1:27017")
MONGO_BASE = entorno("MONGO_BASE", "tienda_mapas")

# 4. Contraseñas
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# 5. Sesiones, cookies y cabeceras
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 60 * 60 * 8
CSRF_COOKIE_HTTPONLY = True  # React recibe el token en el cuerpo de /sesion/, no lo lee de la cookie
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_TRUSTED_ORIGINS = [o for o in entorno("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o]
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"
SECURE_CONTENT_TYPE_NOSNIFF = True
DATA_UPLOAD_MAX_MEMORY_SIZE = 1024 * 1024

# Política de seguridad de contenido: Django solo sirve la interfaz web y el administrador.
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "script-src": [CSP.SELF, CSP.NONCE],
    "style-src": [CSP.SELF],
    "img-src": [CSP.SELF, "data:"],
    "object-src": [CSP.NONE],
    "base-uri": [CSP.NONE],
    "frame-ancestors": [CSP.NONE],
    "form-action": [CSP.SELF],
}

if ENTORNO == "produccion":
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    # Solo declara que el dominio admite la lista de precarga de los navegadores.
    # Inscribirlo es un paso manual aparte en hstspreload.org y es difícil de revertir.
    SECURE_HSTS_PRELOAD = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    if entorno_booleano("DJANGO_DETRAS_DE_PROXY"):
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# 6. Django REST Framework: denegar por defecto y limitar el uso
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.ScopedRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "120/min",
        "user": "240/min",
        "sesion": "5/min",
        "reportes": "10/hour",
        "resenas": "5/hour",
    },
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
}

# 7. Servicios externos
NOMINATIM_URL = entorno("NOMINATIM_URL", "https://nominatim.openstreetmap.org")
OPENMERCANTIL_URL = entorno("OPENMERCANTIL_URL", "https://openmercantil.es")
IDENTIFICACION_CLIENTE = entorno("IDENTIFICACION_CLIENTE", "TiendasEnLiquidacion/0.1 (uso no comercial)")

# 8. Modelo: pesos y huella esperada
PESOS_MODELO = Path(entorno("PESOS_MODELO", str(RAIZ_PROYECTO / "datos" / "pesos" / "mejor.pt")))
HUELLA_PESOS_MODELO = entorno("HUELLA_PESOS_MODELO", "")  # el trabajador se niega a cargar pesos sin ella
DIRECTORIO_ORTOFOTOS = Path(entorno("DIRECTORIO_ORTOFOTOS", str(RAIZ_PROYECTO / "datos" / "ortofotos")))

# 9. Idioma y archivos estáticos
LANGUAGE_CODE = "es-es"
TIME_ZONE = "Europe/Madrid"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "estaticos"

# 10. Registro sin datos personales: solo niveles, módulos y mensajes del propio código
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"simple": {"format": "{asctime} {levelname} {name} {message}", "style": "{"}},
    "handlers": {"consola": {"class": "logging.StreamHandler", "formatter": "simple"}},
    "root": {"handlers": ["consola"], "level": "INFO"},
}
