# Seguridad en Django: dónde está y cómo aplicarla

La seguridad de Django no vive en un único archivo. Está repartida en capas, y cada una protege contra un tipo de ataque distinto. Conviene separarlas en dos grupos:

- **Protecciones que Django trae por defecto**: tu trabajo es no desactivarlas.
- **Protecciones que dependen de ti**: aquí es donde aparecen la mayoría de fallos reales.

## Índice

1. [Mapa de capas](#1-mapa-de-capas)
2. [settings.py: la configuración base](#2-settingspy-la-configuración-base)
3. [Middleware: protecciones globales](#3-middleware-protecciones-globales)
4. [Vistas: la autorización](#4-vistas-la-autorización)
5. [Formularios y serializers: validación de entrada](#5-formularios-y-serializers-validación-de-entrada)
6. [ORM: inyección SQL](#6-orm-inyección-sql)
7. [Plantillas: XSS](#7-plantillas-xss)
8. [Sistema de autenticación](#8-sistema-de-autenticación)
9. [urls.py: superficie de ataque](#9-urlspy-superficie-de-ataque)
10. [Fuera de Django](#10-fuera-de-django)
11. [Checklist final](#11-checklist-final)
12. [Correcciones para Django 6.1 y este proyecto](#12-correcciones-para-django-61-y-este-proyecto)

---

## 1. Mapa de capas

1. **`settings.py`:** Protege contra: Fuga de información, sesiones sin cifrar, cabecera `Host` falsa. Por defecto: Parcial. Error típico: `DEBUG = True` en producción, `SECRET_KEY` en el repositorio.
2. **Middleware:** Protege contra: CSRF, clickjacking, HTTP sin cifrar. Por defecto: Sí. Error típico: `@csrf_exempt` innecesario, quitar middlewares.
3. **Vistas:** Protege contra: Acceso a datos ajenos (IDOR), acciones no autorizadas. Por defecto: **No**. Error típico: Cargar objetos solo por ID.
4. **Formularios / serializers:** Protege contra: Asignación masiva, datos inválidos. Por defecto: Parcial. Error típico: `fields = "__all__"`.
5. **ORM:** Protege contra: Inyección SQL. Por defecto: Sí. Error típico: SQL construido con f-strings.
6. **Plantillas:** Protege contra: XSS. Por defecto: Sí. Error típico: `|safe`, `mark_safe()`.
7. **Autenticación:** Protege contra: Robo y descifrado de contraseñas. Por defecto: Sí. Error típico: Reinventar el login.
8. **`urls.py`:** Protege contra: Enumeración, ReDoS, rutas expuestas. Por defecto: Parcial. Error típico: Rutas de depuración en producción.

---

## 2. `settings.py`: la configuración base

Aquí se decide si el resto de protecciones funcionan en producción. Un solo ajuste mal puesto puede exponer toda la aplicación.

```python
DEBUG = False
SECRET_KEY = env("DJANGO_SECRET_KEY")          # nunca en el repositorio
ALLOWED_HOSTS = ["midominio.com"]

SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
```

### Motivos

- **`DEBUG = False`**: con `DEBUG = True`, cualquier error muestra código fuente, variables locales y configuración.
- **`SECRET_KEY`**: firma sesiones, tokens de restablecimiento de contraseña y datos firmados. Si se filtra, un atacante puede falsificarlos.
- **`ALLOWED_HOSTS`**: evita ataques con cabecera `Host` falsa, que pueden envenenar los enlaces de restablecimiento de contraseña enviados por correo.
- **Opciones `SECURE_*` y cookies seguras**: fuerzan HTTPS y evitan que las cookies de sesión viajen sin cifrar o sean leídas desde JavaScript.

> **Consejo:** ejecuta `python manage.py check --deploy`. Revisa automáticamente la mayoría de estos ajustes.
>
> Si Django está detrás de un proxy o balanceador que termina HTTPS, configura `SECURE_PROXY_SSL_HEADER` para evitar bucles de redirección.

---

## 3. Middleware: protecciones globales

```python
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",   # desde Django 6.0
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
```

### Motivos

El middleware se aplica a **todas** las peticiones, así que protege incluso las vistas que olvidaste proteger.

- **`CsrfViewMiddleware`**: bloquea ataques CSRF, en los que otra web envía formularios en nombre del usuario autenticado.
- **`XFrameOptionsMiddleware`**: impide que tu web se incruste en un iframe ajeno (clickjacking).
- **`SecurityMiddleware`**: añade las cabeceras de HTTPS y HSTS.
- **Content Security Policy**: desde Django 6.0 existe soporte integrado (`ContentSecurityPolicyMiddleware` y el ajuste `SECURE_CSP`). En versiones anteriores se usa `django-csp`. Limita el daño de un posible XSS.

> **Cuidado:** el orden importa. Quitar uno de estos middlewares, o usar `@csrf_exempt` sin necesidad, abre un agujero en toda la aplicación.

---

## 4. Vistas: la autorización

Es **la capa más importante que depende de ti**. Django sabe *quién* es el usuario, pero no puede saber *qué* puede hacer ese usuario según las reglas de tu negocio.

```python
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

@login_required
@require_POST
def borrar_factura(request, pk):
    factura = get_object_or_404(Factura, pk=pk, usuario=request.user)
    factura.delete()
    return redirect("facturacion:lista")
```

### Motivos

- **Filtrar por usuario (`usuario=request.user`)**: el error más común en aplicaciones Django es el **IDOR**, cargar un objeto solo por su ID. Con `Factura.objects.get(pk=pk)`, cualquier usuario autenticado podría borrar facturas ajenas cambiando el número de la URL. Ninguna protección automática lo detecta, porque la petición es técnicamente válida.
- **`@require_POST`**: evita que acciones destructivas se disparen con un simple enlace GET.
- **Denegar por defecto**: desde Django 5.1, `LoginRequiredMiddleware` exige login en todas las vistas y obliga a marcar las públicas con `@login_not_required`. Es más robusto que acordarse de proteger cada vista.
- **Con Django REST Framework**: `LoginRequiredMiddleware` responde a una interfaz web con una redirección a la página de login, no con un error 403. Para una interfaz web, la denegación por defecto se consigue con `DEFAULT_PERMISSION_CLASSES = ["rest_framework.permissions.IsAuthenticated"]` y `AllowAny` explícito en las vistas públicas.

### Mal vs. bien

```python
# Mal: cualquier usuario accede a cualquier factura
factura = Factura.objects.get(pk=pk)

# Bien: solo las facturas del usuario
factura = get_object_or_404(Factura, pk=pk, usuario=request.user)

# Bien, en vistas basadas en clases
class FacturaDetalle(LoginRequiredMixin, DetailView):
    def get_queryset(self):
        return Factura.objects.filter(usuario=self.request.user)
```

---

## 5. Formularios y serializers: validación de entrada

```python
class PerfilForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ["nombre", "bio"]      # nunca "__all__" con datos de usuario
```

### Motivos

- **Campos explícitos**: con `fields = "__all__"`, un atacante puede añadir al POST campos como `is_staff=True` o `saldo=99999` y el formulario los guardará. Esto se llama **asignación masiva**.
- **Usar `form.cleaned_data`**: nunca leas `request.POST` directamente para guardar datos. Así solo entra lo que ha pasado la validación.
- **Django REST Framework**: aplica lo mismo con `fields` y `read_only_fields` en los serializers.

```python
class PerfilSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ["id", "nombre", "bio", "is_staff"]
        read_only_fields = ["id", "is_staff"]
```

---

## 6. ORM: inyección SQL

```python
# Seguro: el ORM parametriza
Producto.objects.filter(nombre=busqueda)

# Seguro: parámetros separados
Producto.objects.raw(
    "SELECT * FROM tienda_producto WHERE nombre = %s", [busqueda]
)

# PELIGROSO: inyección SQL
Producto.objects.raw(
    f"SELECT * FROM tienda_producto WHERE nombre = '{busqueda}'"
)
```

### Motivos

El ORM envía los valores separados de la consulta, así que la entrada del usuario nunca se interpreta como SQL. La protección **desaparece** en cuanto construyes SQL con f-strings o concatenación, ya sea en `raw()`, `extra()`, `RawSQL` o `cursor.execute()`.

> **Regla:** nunca metas datos del usuario dentro del texto de una consulta. Pásalos siempre como parámetros.

---

## 7. Plantillas: XSS

```django
{{ comentario.texto }}                          {# escapado automáticamente #}
{{ comentario.texto|safe }}                     {# peligroso si viene del usuario #}
{{ datos|json_script:"datos-iniciales" }}       {# forma segura de pasar datos a JS #}
```

### Motivos

- **Escapado automático**: Django convierte `<`, `>`, `'`, `"` y `&`, así que un `<script>` escrito por un usuario se muestra como texto.
- **Formas de anularlo**: `|safe`, `mark_safe()` y `{% autoescape off %}`. Úsalas solo con contenido que controles tú.
- **Contextos donde no basta**: dentro de bloques `<script>`, atributos de eventos como `onclick` o URLs `javascript:`. Para pasar datos a JavaScript usa `json_script`.

```html
{{ datos|json_script:"datos-iniciales" }}
<script>
  const datos = JSON.parse(document.getElementById("datos-iniciales").textContent);
</script>
```

---

## 8. Sistema de autenticación

```python
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",   # requiere argon2-cffi
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
```

### Motivos

- **Hashes lentos con sal**: Django nunca guarda contraseñas en texto plano. Si roban la base de datos, descifrarlas resulta muy costoso.
- **Validadores**: impiden contraseñas triviales o parecidas a los datos del usuario.
- **No reinventar**: `django.contrib.auth` ya resuelve problemas sutiles como los ataques de temporización o la caducidad de los tokens de restablecimiento.
- **Refuerzos recomendados**: limitar intentos de login (`django-axes`) y añadir 2FA (`django-otp`), sobre todo en cuentas de staff.
- **Límite de intentos en una interfaz web**: Django REST Framework lo trae con `ScopedRateThrottle`, sin dependencias extra. Los contadores viven en la caché; con varios procesos, la caché debe ser compartida, por ejemplo Redis, o cada proceso contará por separado.

---

## 9. `urls.py`: superficie de ataque

`urls.py` no aplica la autorización, pero cómo defines las rutas influye en la exposición de la aplicación.

### 9.1. Convertidores estrictos

```python
urlpatterns = [
    path("pedidos/<int:pk>/", views.detalle_pedido, name="detalle_pedido"),
    path("facturas/<uuid:factura_id>/", views.factura, name="factura"),
    path("blog/<slug:slug>/", views.post, name="post"),
]
```

**Motivo:** el convertidor descarta entradas con formato inválido antes de llegar a la vista (devuelve 404). Evita `<str:...>` y `<path:...>` cuando no los necesites, porque aceptan casi todo.

### 9.2. Expresiones regulares ancladas y acotadas

```python
# Mal: sin anclas y con cuantificador anidado
re_path(r"archivo/(?P<nombre>(\w+)+)", views.archivo)

# Bien
re_path(r"^archivo/(?P<nombre>[\w-]{1,64})/$", views.archivo)
```

**Motivo:** sin `^` y `$` el patrón puede coincidir en lugares inesperados. Cuantificadores anidados como `(\w+)+` provocan **ReDoS**, donde una URL larga bloquea un worker y causa una denegación de servicio.

### 9.3. UUID en recursos sensibles

**Motivo:** los IDs secuenciales permiten enumerar recursos. Un UUID lo dificulta, pero **no sustituye** la comprobación de propiedad en la vista (ver sección 4).

### 9.4. Nada sensible en la URL

Evita rutas como `api/<api_key>/datos/`.

**Motivo:** las URLs quedan en logs del servidor y del proxy, en el historial del navegador y en la cabecera `Referer` enviada a terceros. Los secretos van en el cuerpo de un POST o en cabeceras.

### 9.5. Ruta del admin configurable

```python
path(settings.ADMIN_URL, admin.site.urls)
```

**Motivo:** `/admin/` es lo primero que prueban los bots. Cambiarla reduce el ruido, pero sigue haciendo falta 2FA, límite de intentos y, si es posible, restricción por IP.

### 9.6. Rutas de desarrollo solo con `DEBUG`

```python
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += [path("__debug__/", include("debug_toolbar.urls"))]
```

**Motivo:** Debug Toolbar muestra SQL, configuración y datos de sesión. En producción los ficheros los sirve Nginx, un CDN o almacenamiento tipo S3.

### 9.7. Orden de los patrones

```python
urlpatterns = [
    path("usuarios/admin/", views.panel_admin_usuarios),   # específica primero
    path("usuarios/<str:nombre>/", views.perfil_publico),  # genérica después
]
```

**Motivo:** Django usa la primera coincidencia. Una ruta genérica colocada antes oculta la específica y envía la petición a una vista con otras reglas de acceso.

### 9.8. Namespaces, `reverse()` y redirecciones seguras

```python
from django.utils.http import url_has_allowed_host_and_scheme

siguiente = request.GET.get("next", "")
if not url_has_allowed_host_and_scheme(siguiente, allowed_hosts={request.get_host()},
                                       require_https=request.is_secure()):
    siguiente = reverse("inicio")
return redirect(siguiente)
```

**Motivo:** los namespaces evitan que `reverse()` resuelva a la vista equivocada. Validar `?next=` evita **redirecciones abiertas**, muy usadas en phishing.

### 9.9. Auditar los `include()` de terceros

**Motivo:** un `ModelViewSet` de DRF crea rutas de crear, editar y borrar automáticamente. Si solo necesitas lectura, usa `ReadOnlyModelViewSet`. Para listar todas las rutas activas: `python manage.py show_urls` (de `django-extensions`). Sin añadir esa dependencia, una prueba puede recorrer `get_resolver().url_patterns`, como hace `test-ciberseguridad/test_rutas.py`.

---

## 10. Fuera de Django

Parte de la seguridad no depende del framework:

- **Servidor web / balanceador**: HTTPS, cabeceras de seguridad y límites de tamaño de petición.
- **Base de datos**: usuario con permisos mínimos, sin acceso de superusuario desde la aplicación.
- **Secretos**: variables de entorno o un gestor de secretos, nunca en el repositorio.
- **Dependencias**: mantenerlas actualizadas y auditarlas con `pip-audit`.
- **Django**: aplicar las versiones de parche, que es donde llegan las correcciones de seguridad.
- **Logs y monitorización**: registrar intentos de login fallidos y errores 403/500 para detectar ataques.

---

## 11. Checklist final

### Configuración
- [ ] `DEBUG = False` en producción
- [ ] `SECRET_KEY` fuera del repositorio
- [ ] `ALLOWED_HOSTS` definido con los dominios reales
- [ ] HTTPS forzado, HSTS activado y cookies `Secure`
- [ ] `python manage.py check --deploy` sin avisos relevantes

### Middleware
- [ ] `SecurityMiddleware`, `CsrfViewMiddleware` y `XFrameOptionsMiddleware` activos
- [ ] Ningún `@csrf_exempt` sin justificación
- [ ] Content Security Policy configurada

### Vistas y datos
- [ ] Todas las vistas privadas exigen autenticación (idealmente con denegación por defecto)
- [ ] Los objetos se filtran por usuario o permisos, nunca solo por ID
- [ ] Las acciones destructivas solo aceptan POST
- [ ] Formularios y serializers con campos explícitos

### ORM y plantillas
- [ ] Ninguna consulta SQL construida con f-strings o concatenación
- [ ] Ningún `|safe` o `mark_safe()` sobre contenido de usuarios
- [ ] Datos a JavaScript pasados con `json_script`

### URLs
- [ ] Convertidores estrictos y regex ancladas
- [ ] Sin secretos en las URLs
- [ ] Admin en ruta personalizada, con 2FA y límite de intentos
- [ ] Rutas de depuración solo con `DEBUG`
- [ ] Parámetros `next` validados

### Entorno
- [ ] Dependencias auditadas y Django actualizado
- [ ] Usuario de base de datos con permisos mínimos

---

## 12. Correcciones para Django 6.1 y este proyecto

Revisión del 2026-11-03, con Django 6.1.2 y Django REST Framework 3.18.3.

### Cómo se verificó

1. **`check --deploy`:** sin avisos con la configuración de producción de `backend/config/settings.py`.
2. **Bandit:** sin hallazgos sobre `backend`, `modelo` y `marketing`.
3. **`pip-audit` y `npm audit`:** sin vulnerabilidades conocidas en las versiones fijadas.
4. **Pruebas de `test-ciberseguridad`:** 25 superadas.
5. **Skill `security-review`:** no se pudo ejecutar, porque revisa los cambios pendientes de un repositorio Git y el proyecto todavía no lo es. Queda pendiente.

### Correcciones al texto anterior

1. **Política de seguridad de contenido:** el middleware de Django 6.0 debe aparecer en la lista de la sección 3. Se configura con `SECURE_CSP` y las constantes de `django.utils.csp.CSP`.
2. **Denegación por defecto con Django REST Framework:** se hace con `DEFAULT_PERMISSION_CLASSES`, no con `LoginRequiredMiddleware`. Detalle en la sección 4.
3. **Límite de intentos:** con Django REST Framework basta `ScopedRateThrottle`, y la caché debe ser compartida entre procesos. Detalle en la sección 8.

### Novedades que el texto anterior no cubría

1. **Token contra falsificación en el inicio de sesión:** `SessionAuthentication` de Django REST Framework solo exige el token a usuarios ya autenticados. Una vista de login pública debe llamar a `SessionAuthentication().enforce_csrf(request)`, o una web ajena podría iniciar sesión en nombre de la víctima con la cuenta del atacante.
2. **Aplicación de una sola página:** si la cookie `csrftoken` es `HttpOnly`, JavaScript no puede leerla. La solución es entregar el token en el cuerpo de una respuesta, como hace `/api/v1/cuentas/sesion/`, y guardarlo solo en memoria.
3. **Precarga de HSTS:** `check --deploy` avisa si falta `SECURE_HSTS_PRELOAD = True`. Activarlo solo declara que el dominio la admite. Inscribirlo en la lista de los navegadores es un paso manual y difícil de revertir.
4. **Producción con `DEBUG`:** además de ponerlo a `False`, conviene que el arranque falle si alguien lo activa en producción. `settings.py` lanza `ImproperlyConfigured` en ese caso.
5. **Salida solo en formato JSON:** `DEFAULT_RENDERER_CLASSES` sin la interfaz navegable de Django REST Framework reduce lo que se expone en producción.
6. **Tamaño de petición:** `DATA_UPLOAD_MAX_MEMORY_SIZE` limita el cuerpo de cada petición; aquí, a 1 MB.
7. **MongoDB:** el ORM no lo protege. Los filtros se construyen en el servidor y convierten cada valor a número o identificador antes de consultar, para que nunca llegue un operador como `$ne` desde la petición.
8. **Soporte de versiones:** Django 6.1 tiene soporte hasta diciembre de 2027. Django 6.2, de soporte largo, está previsto para abril de 2027.

---

## Resumen

Django te protege por defecto contra **CSRF, XSS, inyección SQL y clickjacking**, y almacena bien las contraseñas. Casi todos los fallos reales vienen de dos sitios:

1. **Desactivar esas protecciones**: `|safe`, `@csrf_exempt`, SQL con f-strings, `DEBUG = True`.
2. **La autorización en las vistas**, que es responsabilidad exclusivamente tuya.

Si solo pudieras revisar dos cosas, que sean `settings.py` con `check --deploy` y que cada vista compruebe que el usuario puede acceder a ese objeto concreto.