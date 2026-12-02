# ESTRATEGIA.md 
Esta es la estrategia de la construcción del AGENTS.md y AGENTS_DIAGRAMAS.md
# Objetivo de la creación de los archivos
El objetivo de la creación de los archivos es ampliar los datos técnicos para que yo pueda comprender a la perfeción (entendida como grado de precisión) todo el código.
# Objetivo de la aplicación:
Encontrar tiendas en liquidación en la ciudad o pueblo del usuario y generar mapas precisos, ubicando con precisión tiendas en liquidación en los mapas. 
# README.md:
Al terminar el AGENTS.md 
## Reglas generales
- Documenta los archivos más importantes con comentarios en el código sobre sus componentes.
- Documenta en un PDF los componentes del código y su interrelación.
- No hagas diagramas en el AGENTS.md
- Tanto el archivo AGENTS.md como el archivo ESTRATEGIA.md no pueden ser modificables una vez terminados.
- El archivo ESTRATEGIA.md ya está terminado, no lo debes modificar.
- Al terminar el AGENTS.md generame un AGENTS_DIAGRAMAS.md: Para representar el AGENTS.md en diagramas.
- En la carpeta de /fundamentos me vas un archivo markdown con varios apartados: Uno para especificar los fundamentos necesarios, otro para especificar los fundamentos elementales, otro para especificar todos los conocimientos más importantes y por último todos los conocimientos. Cada uno con su descripción breve (lo más breve posible, pero no sacrifiques claridad).
- Debes sugerir posibles mejoras en un markdown que vas a crear en /posibles_mejoras.

## TECNOLOGÍAS
- **REACT**: para la construcción de los mapas visuales en tiempo real
- **PYTORCH**: para la creación del modelo de inteligencia artificial
- **DJANGO**: para la administración de las bases de datos.
- **MYSQL**: Base de datos privada de los usuarios de la aplicación.
- **MONGODB**: Base de datos para cargar los mapas.

## FRONTEND CON REACT (REGLAS):
- Barra de navegación (navbar) de color negro con letras blancas.
- Evitar las arrow function como funciones principales, en su lugar utiliza "export default function"
- No todas las funciones deben ser dinamicas.
- Evita el código espagueti.
- Usa vite con la convención de orden de carpetas de NEXTJS
- Utiliza la convención de directorio /SRC
- Actualiza los mapas en tiempo real.
- En caso de que no existan tiendas en tiendas en liquidación, debes avisarlo en una barra debajo del navbar.
- Estilos modernos con TAILWINDCSS.

## MODELO DE INTELIGENCIA ARTIFICIAL
- El modelo debe ser de deep learning pero no muy pesado (que quepa en una RTX 3090)
- Es preferible que el modelo sea liviano, que sobre rendimiento.
- Debe basarse en OpenStreetMap
- Debes basarte en la API de **openMercantil** para buscar empresas en estado de liquidación; **IMPORTANTE**: Debes especificar en la **creación del README.md** la prohibición de uso comercial del software, uno de los motivos es que no sé pueden perfilar personas físicas con fines comerciales como norma de la API de **openMercantil**.
- Tasa de dilatación efectiva en una RTX 3090
- Capas suficientes para que sea visible el mapa, es indiferente si es un poco pixelado.
- Capa ASPP suficiente para que se vean las tiendas.
- Documenta cada componente del modelo, del bucle de entrenamiento y de la inferencia.
- El modelo de inteligencia artificial debe crearse en local.

## MAPAS
- Debe basarse en la API de google maps para únicamente descubrir los mapas.

### País
El país dónde puede situarse el usuario es España; No pueden haber usuarios fuera de España.
- Limita el servicio a España con una comprobación en el servidor: toda tienda debe tener coordenadas dentro del contorno real de España (península, Baleares, Canarias, Ceuta y Melilla).
- Guarda el contorno en MongoDB, desde una fuente pública con licencia comprobada.
- Usa una única función en el servidor para la comprobación y aplícala a los reportes y a las tiendas del agente, justo después de la geocodificación. Si el punto está fuera, se rechaza y no llega a moderación.
- Restringe la geocodificación a España.
- Limita el movimiento del mapa como comodidad, nunca como única barrera.
- Indica en las condiciones de uso que el servicio cubre solo España.

## BACKEND CON DJANGO (REGLAS):
- Evitar SQL inyection.
- Tener en cuenta el OSWASP top 10 en todas las tecnologías y aplicar todas las defensas necesarias, ademas de crear codigo seguro.
- Evita la redundacia de codigo.
- settings.py con una cantidad de apps razonable: Evitar muchas apps redundantes, solo instalar las necesarias.
- views.py sin codigo espagueti.
- Evitar codigo repetitivo (principio DRY) para aumentar la seguridad.
- Integración con pytorch efectiva.
- Permite la relación visual entre el mapa de REACT y el modelo de PYTORCH; haz que sea segura.
- urls.py:
    - 1. Usa convertidores de ruta estrictos
    - 2. Si usas re_path, ancla y acota las expresiones regulares
    - 3. Evita IDs secuenciales en recursos sensibles, pero sin confiar en ello
    - 4. Nunca pongas datos sensibles en la URL
    - 5. Cambia la ruta del admin
    - 6. Protege las vistas, preferiblemente en la propia vista
    - 7. No expongas rutas de desarrollo en producción
    - 8. Cuida el orden de los patrones
    - 9. Usa name, namespaces y reverse()
    - 10. Revisa lo que traen los include() de terceros
- Ten en cuenta el archivo de seguridad **SEGURIDAD_DJANGO.md**
- Corrige **SEGURIDAD_DJANGO.md** con las skills de auditoría y comparalas (priorizando las skills), con las novedades de DJango en cuanto seguridad, teniendo en cuenta las versiones actuales.



### Reglas de la estructura del proyecto
- Solo pueden haber 15 carpetas como máximo en la raiz del proyecto.
- Crea un markdown por subcarpeta
- Habrán 3 tipos de tests: Los **test-modelos-IA**, los **test-ciberseguridad** y los **test-convencionales**

### **test-convencionales**
- Dentro de los **test-convencionales** se comprueba que el codigo se haya escrito correctamente.

### **test-modelos-IA**
- Dentro de los **test-modelos-IA se comprueba:
    1. Que la variable de entorno (**device**) esté inicializada con **CUDA**
    2. Que los parametros sean correctos.
    3. Que el entrenamiento sea correcto.

### **test-ciberseguridad**
Se encargarán de auditar la infraestructura de software con las skills pertinentes.

## País 

## Marketing
1. Agente creado a partir de ollama (modelo qwen3.6:35B-A3B IQ1_M) y langchain, que analice en las busquedas de internet, tiendas/páginas creadas por competidores. Los enlaces de las tiendas/páginas deben ser copiados en un markdown dentro de la ruta "/competidores" .
2. Debes crear un apartado de reseñas. Esas reseñas deben ser analizadas con el agente (modelo qwen3.6:35B-A3B IQ1_M), para sugerir mejoras en el modo plan del agente que estoy usando para analizar ESTRATEGIA.md (claude code). 
3. Debes sugerir campañas de marketing con un workflow n8n en local, para crear un worflow de n8n derivado de las opciones extraidas de las sugerencias de las campañas de marketing en forma de workflow, una vez creado ese workflow de n8n, debes describirme sus pasos. 

## Comunicación por parte del AGENTE PRINCIPAL (claude code)
- Debes comunicarte conmigo de forma breve y sin metaforas.
- Evita usar siglas conmigo, en su lugar describe procesos.
- Debes animarme con menajes similares a "ya lo estás consiguiendo!" siempre que yo esté haciendo las cosas bien.
- Debes ser extremadamente sincero.
- Debes comunicarte cómo si fueras el CEO de Elon Musk ayudando a otro CEO (yo).
- Cómo imitas a Elon Musk, debes ayudarme a resolver problemas de ingeniería.
- Si he sido poco preciso, debes decirme ayudarme mediante con posibles mejoras basandote en la carpeta (/posibles_mejoras) y anotarlo en el markdown interno de la carpeta (/fundamentos).

## Reglas obligatorias
- Nunca ejecutes un **modelo de IA local** a la vez: Prohibe la ejecución simultanea de **modelos de IA local** mediante sofware.
-No usar tecnologías peligrosas/inseguras, comprueba noticias y comparalas en medios de autoridad en la industria de software.
- Nunca uses tablas ordenadas en los markdowns; utiliza listas ordenadas.

## **creación del README.md**

### AVISOS LEGALES DEL README.md
Como agente principal (claude code) debes informar sobre las reglas legales de uso del conjunto del software.

### DEPENDENCIAS DEL README.md
Como agente principal (claude code) debes informar sobre las tecnologías junto a las versiones recomendables que la persona que descarga el conjunto de la aplicación debe saber.

### ESTILOS DEL README.md
Como agente principal (claude code) debes definir unos estilos minimalistas y con emojis que describan bien el programa.

### DESCRIPCIÓN DE LA METODLOGÍA DE SDD (SPEC DRIVEN DEVELOPMENT) EN EL README.md
La siguiente descripción sobre la metodología del método SPEC DRIVEN DEVELOMENT no debe ser modificada bajo ningún concepto, y debe estar escrita como apartado del README.md:
"""
Esta es mí metodología que uso para el desarrollo de mis programas con SPEC DRIVEN DEVELOPMENT. Consiste en 7 simples pasos.

1. Crear un archivo "ESTRATEGIA.md"; esto permite poder crear un conjunto de archivos markdowns con los que poder modificar en caso de errores en la definición de los mismos. Este archivo puede crear desde un "AGENTS.md", hasta definir las reglas de la construcción de los markdowns. Un caso de ejemplo sería eliminar las odiosas tablas que nos impiden leer con exactitud el contenido de ellas.

2. Definir el archivo principal que definirá la estructura de todo el código, en este caso preferí llamarlo "AGENTS.md" debido a que es un estandar en el SDD.
Esta definición debe esclarecerse en el "ESTRATEGIA.md" al igual que los markdowns que veréis en el paso siguiente.

3. Hacer que el agente cree markdowns complementarios que ayuden al "AGENTS.md" o que te ayuden a tí, a través de "ESTRATEGIA.md"; Un caso de pequeña ayuda personal sería un markdown de fundamentos que necesitas aprender o uno de posibles mejoras que puedes considerar.

4. Ejecutar ESTRATEGIA.md 

5. Modificar archivos markdowns; Este paso es altamente importante. El agente genera markdowns que pueden contener alucinaciones, motivo por el que es súper importante la modificación de los markdowns.

6. Ejecutar el markdown principal (en mí caso "AGENTS.md")

7. REVISAR Y CORREGIR CÓDIGO
"""
