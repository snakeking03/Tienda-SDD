# backend

Proyecto Django 6.1 con Django REST Framework. Reglas de negocio, acceso, administración y cola de trabajos.

## Estructura

1. **`config/`:** configuración, rutas raíz y punto de arranque web. `settings_pruebas.py` usa SQLite en memoria.
2. **`cuentas/`:** sesión y permisos. `permisos.py` define quién es moderador.
3. **`mapas/`:** tiendas, reportes y moderación.
   1. `services.py`: geocodifica, comprueba España, ajusta al edificio y calcula la confianza.
   2. `repositorio_mongo.py`: único acceso a MongoDB.
   3. `geocodificacion.py`: Nominatim limitado a España.
   4. `openmercantil.py`: empresas en liquidación del boletín mercantil.
4. **`resenas/`:** reseñas de la aplicación, sin autor en la salida pública.
5. **`tareas/`:** cola de trabajos de inteligencia artificial y su trabajador único.

Cada aplicación separa `views.py` (recibe y responde), `services.py` (reglas) y `serializers.py` (valida).

## Comandos

1. **`python manage.py migrate`:** crea las tablas en MySQL.
2. **`python manage.py cargar_contorno_espana archivo.geojson --fuente "Nombre y licencia"`:** carga el contorno.
3. **`python manage.py buscar_empresas_liquidacion`:** consulta diaria a openMercantil. Sin modelo de inteligencia artificial.
4. **`python manage.py trabajador_ia`:** ejecuta las tareas de inteligencia artificial de una en una.
5. **`python manage.py check --deploy`:** revisa la configuración de producción.

## Variables de entorno

Están en `infraestructura/.env.ejemplo`. Sin `DJANGO_SECRET_KEY`, `DJANGO_ADMIN_URL` o `MYSQL_CONTRASENA`, el servidor no arranca.

## Usuarios

No hay registro público. El administrador crea las cuentas y añade a los moderadores al grupo `moderadores`.
