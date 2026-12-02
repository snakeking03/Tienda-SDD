# 🏷️ Tiendas en liquidación

Mapa de tiendas en liquidación en España, con ubicación ajustada a cada edificio y revisión humana antes de publicar.

## ✨ Qué hace

1. 🗺️ Muestra en un mapa las tiendas en liquidación del área visible y lo actualiza cada 15 segundos.
2. 🧾 Reúne tres fuentes: reportes de usuarios, un agente local que lee páginas web y empresas en liquidación según openMercantil.
3. 🏢 Ajusta cada tienda a su edificio con un modelo DeepLabV3+ propio, entrenado con datos abiertos.
4. ✅ No publica nada sin la aprobación de un moderador.
5. 🇪🇸 Cubre solo España.

## ⚖️ Avisos legales

1. 🚫 **Uso no comercial.** Queda prohibido el uso comercial de este software, de sus datos y de cualquier obra derivada. Uno de los motivos es que la interfaz de openMercantil prohíbe perfilar personas físicas con fines comerciales. Se permite usarlo, estudiarlo y modificarlo sin fines comerciales.
2. 🏛️ **openMercantil y Boletín Oficial del Estado.** Los datos mercantiles se publican con licencia Creative Commons de atribución 4.0. Toda reutilización debe citar «Basado en datos de la Agencia Estatal Boletín Oficial del Estado», indicar que openMercantil es el intermediario y no presentar los datos como fuente oficial. Está prohibido alterar su sentido.
3. 👤 **Protección de datos.** El software no guarda nombres de administradores ni de liquidadores, no consulta las rutas de personas de openMercantil y muestra las reseñas sin autor. Quien lo instale responde de cumplir el Reglamento General de Protección de Datos y la Ley Orgánica 3/2018.
4. 🗺️ **OpenStreetMap.** Los edificios y la geocodificación usan datos de OpenStreetMap, con licencia ODbL: exigen atribución y pueden imponer condiciones a las bases derivadas. El servidor público de Nominatim admite como máximo una petición por segundo y prohíbe los usos masivos.
5. 🌍 **Google Maps.** El mapa base se rige por las condiciones de Google Maps Platform. La clave debe restringirse por dominio, y el proyecto no guarda contenido de Google.
6. 🏪 **Liquidación societaria.** Una empresa en liquidación según el boletín mercantil está cerrando como sociedad. Eso no garantiza una venta de existencias, y su dirección registral puede no ser su tienda. Publicar por error que un negocio está en liquidación puede causarle daño; por eso la moderación es obligatoria.
7. 🤖 **Modelos de lenguaje.** Cada modelo descargado en Ollama tiene su propia licencia; compruébala antes de usarlo.
8. 📄 **Sin garantía.** El software se entrega tal cual. Este apartado no es asesoramiento jurídico.

## 📦 Dependencias

Versiones recomendadas, comprobadas el 2026-11-03.

### Sistema

1. 🐍 **Python 3.12 o superior.** Probado con 3.14.
2. 🟩 **Node.js 22.**
3. 🐳 **Docker con Compose.**
4. 🎮 **Tarjeta NVIDIA con CUDA**, por ejemplo una RTX 3090, solo para entrenar y segmentar.
5. 🧱 **Cabeceras de desarrollo de MySQL**, para compilar `mysqlclient`.

### Servidor

1. **Django** 6.1.2
2. **Django REST Framework** 3.18.3
3. **argon2-cffi** 25.1.0
4. **mysqlclient** 2.3.0
5. **pymongo** 4.19.0
6. **httpx** 0.28.1
7. **gunicorn** 26.2.0

### Modelo

1. **PyTorch** 2.15.0, en su variante para CUDA
2. **torchvision** 0.29.2
3. **NumPy** 2.5.4
4. **rasterio** 1.5.2
5. **Shapely** 2.2.0

### Agente

1. **langchain-core** 1.7.4
2. **langchain-ollama** 1.1.0
3. **Pydantic** 2.14.2

### Interfaz

1. **React** 19.3.1
2. **React Router** 8.5.1
3. **@vis.gl/react-google-maps** 1.10.2
4. **Vite** 8.3.5
5. **Tailwind CSS** 4.3.4
6. **Vitest** 5.1.0

### Servicios

1. **MySQL** 8.4
2. **MongoDB** 8.0
3. **Ollama** 0.17.1 o superior, que corrige CVE-2026-7482
4. **SearXNG**, con la versión fijada en `infraestructura/.env`
5. **n8n**, opcional, siempre en su última versión corregida y solo en `127.0.0.1`

## 🚀 Puesta en marcha

1. Copia `infraestructura/.env.ejemplo` como `infraestructura/.env` y rellena cada valor.
2. Levanta los servicios: `cd infraestructura && docker compose --env-file .env up -d`.
3. Instala el servidor: `python -m venv .venv && . .venv/bin/activate && pip install -r backend/requirements.txt`.
4. Carga las variables: `set -a; . infraestructura/.env; set +a`.
5. Crea las tablas y un administrador: `cd backend && python manage.py migrate && python manage.py createsuperuser`.
6. Carga el contorno de España: `python manage.py cargar_contorno_espana contorno.geojson --fuente "Nombre y licencia"`.
7. Arranca el servidor: `python manage.py runserver 127.0.0.1:8000`.
8. Arranca la interfaz: `cd frontend && npm install --ignore-scripts && npm run dev`.
9. Programa una vez al día: `python manage.py buscar_empresas_liquidacion`.

## 🧪 Pruebas

1. **Convencionales:** `cd test-convencionales && python -m pytest`, y `cd frontend && npm test`.
2. **Modelos:** `cd test-modelos-IA && python -m pytest`, en la máquina con la tarjeta gráfica.
3. **Ciberseguridad:** `bash test-ciberseguridad/auditar.sh`.

## 🗂️ Estructura

La arquitectura completa está en `AGENTS.md`, sus diagramas en `AGENTS_DIAGRAMAS.md` y cada carpeta tiene un markdown que la explica.

## 🧭 Metodología de Spec Driven Development

Esta es mí metodología que uso para el desarrollo de mis programas con SPEC DRIVEN DEVELOPMENT. Consiste en 7 simples pasos.

1. Crear un archivo "ESTRATEGIA.md"; esto permite poder crear un conjunto de archivos markdowns con los que poder modificar en caso de errores en la definición de los mismos. Este archivo puede crear desde un "AGENTS.md", hasta definir las reglas de la construcción de los markdowns. Un caso de ejemplo sería eliminar las odiosas tablas que nos impiden leer con exactitud el contenido de ellas.

2. Definir el archivo principal que definirá la estructura de todo el código, en este caso preferí llamarlo "AGENTS.md" debido a que es un estandar en el SDD.
Esta definición debe esclarecerse en el "ESTRATEGIA.md" al igual que los markdowns que veréis en el paso siguiente.

3. Hacer que el agente cree markdowns complementarios que ayuden al "AGENTS.md" o que te ayuden a tí, a través de "ESTRATEGIA.md"; Un caso de pequeña ayuda personal sería un markdown de fundamentos que necesitas aprender o uno de posibles mejoras que puedes considerar.

4. Ejecutar ESTRATEGIA.md 

5. Modificar archivos markdowns; Este paso es altamente importante. El agente genera markdowns que pueden contener alucinaciones, motivo por el que es súper importante la modificación de los markdowns.

6. Ejecutar el markdown principal (en mí caso "AGENTS.md")

7. REVISAR Y CORREGIR CÓDIGO
# Tienda-Metodolog-a-SDD
# Tienda-Metodolog-a-SDD
# Tienda-Metodolog-a-SDD
# Tienda-Metodolog-a-SDD
# Tienda-Metodolog-a-SDD
# Tienda-Metodolog-a-SDD
# Tienda-Metodolog-a-SDD
# Tienda-Metodolog-a-SDD
# Tienda-Metodolog-a-SDD
