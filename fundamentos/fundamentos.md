# Fundamentos

## Fundamentos necesarios

Lo imprescindible para entender el proyecto completo.

- **Python:** lenguaje de Django, PyTorch y el agente.
- **JavaScript:** lenguaje de React.
- **HTTP:** protocolo de petición y respuesta entre navegador y servidor.
- **Bases de datos:** MySQL guarda tablas; MongoDB guarda documentos.
- **Redes neuronales:** funciones con pesos que aprenden de ejemplos.
- **Coordenadas geográficas:** latitud y longitud ubican un punto en la Tierra.
- **Seguridad web:** todo dato externo se considera no confiable.

## Fundamentos elementales

La base mínima de cada pieza.

- **Componente de React:** función que devuelve interfaz.
- **Estado:** dato que, al cambiar, actualiza la interfaz.
- **Vista de Django:** función que recibe una petición y devuelve una respuesta.
- **Modelo de Django:** clase que representa una tabla.
- **Migración:** cambio versionado de la estructura de la base.
- **Tensor:** matriz de números con la que trabaja PyTorch.
- **Pérdida:** número que mide cuánto se equivoca el modelo.
- **Gradiente:** dirección en la que cambiar cada peso.
- **Época:** una pasada completa por los datos de entrenamiento.
- **Lote:** grupo de ejemplos procesados a la vez.

## Conocimientos más importantes

Lo que decide si el producto funciona.

- **Segmentación semántica:** asigna una clase a cada píxel.
- **Convolución dilatada:** filtro con huecos que amplía el contexto sin añadir parámetros.
- **ASPP:** varias convoluciones dilatadas en paralelo para ver varias escalas.
- **Paso de salida:** cuánto se reduce la imagen dentro del modelo.
- **Intersección sobre unión:** mide el solape entre predicción y etiqueta.
- **Georreferenciación:** relación entre cada píxel y su posición real.
- **Geocodificación:** conversión de una dirección en coordenadas.
- **Control de acceso:** comprobar permisos en cada recurso, en el servidor.
- **Inyección de instrucciones:** texto externo que intenta dar órdenes a un modelo de lenguaje.
- **Exclusión mutua:** garantía de que solo un proceso use un recurso a la vez.
- **Liquidación societaria:** fase en la que una empresa disuelta vende sus bienes y paga sus deudas antes de extinguirse. No equivale a una venta con descuento.

## Todos los conocimientos

Mapa completo del proyecto.

### Frontend

- **Vite:** compila y sirve la aplicación durante el desarrollo.
- **Enrutado:** relación entre dirección web y pantalla.
- **Componente estático:** no consulta datos en ejecución.
- **Sondeo:** pedir datos cada cierto intervalo.

### Backend

- **Django REST Framework:** ayuda a construir interfaces web.
- **Serializador:** valida y convierte datos.
- **Capa de servicios:** concentra las reglas de negocio.
- **ORM:** genera consultas seguras desde código Python.
- **Cola de tareas:** lista de trabajos pendientes.
- **Argon2:** algoritmo para proteger contraseñas.
- **Identificador aleatorio:** evita revelar el orden de los recursos.

### Modelo

- **DeepLabV3+:** arquitectura de segmentación con ASPP y decodificador.
- **MobileNetV3:** codificador ligero.
- **Pérdida Dice:** favorece el solape en clases pequeñas.
- **AdamW:** optimizador que ajusta los pesos.
- **Precisión mixta:** usa números más ligeros para ahorrar memoria.
- **Sobreajuste:** memorizar ejemplos sin generalizar.
- **Punto de control:** copia guardada de los pesos.
- **Inferencia:** usar el modelo ya entrenado.

### Mapas

- **Ortofoto:** foto aérea corregida para medir distancias.
- **Tesela:** recorte cuadrado de un mapa.
- **Polígono:** contorno geográfico de un edificio.
- **OpenStreetMap:** mapa abierto creado por voluntarios.
- **Atribución:** obligación de citar la fuente de los datos.

### Datos mercantiles

- **Boletín Oficial del Registro Mercantil:** diario oficial donde se publican los actos de las empresas españolas.
- **openMercantil:** interfaz no oficial que ordena ese boletín y lo sirve en formato JSON.
- **Disolución, liquidación y extinción:** las tres fases del cierre de una sociedad, en ese orden.
- **Domicilio social:** dirección registral de una empresa; puede no ser su tienda.
- **Código de actividad económica:** número que clasifica a qué se dedica una empresa; el 47 es comercio al por menor.
- **Identificador fiscal de sociedad:** empieza por letra y distingue a una empresa de una persona física.
- **Perfilado:** reunir datos de una persona para evaluarla o dirigirse a ella. openMercantil lo prohíbe con fines comerciales.
- **Licencia de atribución:** permite reutilizar datos citando su origen.
- **Presupuesto de peticiones:** número máximo de consultas al día que admite un servicio gratuito.

### Agente y marketing

- **Ollama:** ejecuta modelos de lenguaje en local.
- **LangChain:** conecta modelos con datos y herramientas.
- **Cuantización:** comprime pesos a cambio de calidad.
- **n8n:** automatiza pasos en flujos visuales.
- **Consentimiento:** permiso necesario para enviar comunicaciones.

### Seguridad

- **OWASP Top 10:** lista de los diez riesgos web principales.
- **CVE:** identificador público de una vulnerabilidad.
- **Cadena de suministro:** riesgo que entra por dependencias.
- **Falsificación de peticiones:** una web ajena actúa con tu sesión.
- **Política de seguridad de contenido:** orígenes que el navegador acepta.
- **Bloqueo de archivo:** marca del sistema operativo que solo un proceso puede tener; se libera sola si el proceso se cae.
- **Huella criptográfica:** resumen único de un archivo; si cambia un byte, cambia la huella.
- **Límite de peticiones:** número máximo de intentos por minuto para frenar ataques de fuerza bruta.

### Pruebas

- **Prueba unitaria:** comprueba una pieza aislada.
- **Prueba de integración:** comprueba varias piezas juntas.
- **Análisis estático:** revisa el código sin ejecutarlo.

## Imprecisiones de la estrategia

Cada punto se resuelve en `posibles_mejoras/posibles_mejoras.md`.

1. **Línea 8:** "Al terminar el AGENTS.md" queda sin completar. Interpretación aplicada: Crear `README.md` después de aprobar `AGENTS.md`.
2. **Línea 21:** No define "tiempo real". Interpretación aplicada: Actualizar cada 15 segundos.
3. **Línea 29:** "No todas las funciones deben ser dinámicas" no dice cuáles. Interpretación aplicada: Portada y textos estáticos; mapa y sesión dinámicos.
4. **Línea 39:** La tasa de dilatación no depende de la tarjeta gráfica, sino de la escala de la imagen. Interpretación aplicada: Tasas 6, 12 y 18.
5. **Línea 46:** "API de Google Earth" no identifica un producto concreto. Interpretación aplicada: Google solo muestra el mapa base.
6. **Línea 68 de una versión anterior:** `SEGURIDAD_DJANGO.md` no existía. Resuelto: el propietario lo aportó y se corrigió el 2026-11-03.
7. **Línea 69:** "Skills de auditoría" no nombra cuáles. Interpretación aplicada: Usar `security-review`.
8. **Línea 80:** `device` es una variable de PyTorch, no de entorno. Interpretación aplicada: Comprobar que su valor sea `cuda`.
9. **Línea 88:** El nombre del modelo no coincide con una etiqueta oficial confirmada. Interpretación aplicada: Validarlo al descargarlo.
10. **Línea 102:** "Nunca ejecutes un modelo de IA local a la vez" admite dos lecturas. Interpretación aplicada: Nunca más de un modelo simultáneo.
11. **Línea 105:** "Tablas ordenadas" no es un término definido, y "utiliza" aparece repetido. Interpretación aplicada: Ninguna tabla en ningún markdown; se usan listas ordenadas.
12. **Todo el documento:** No indica idioma; el país ya está definido en la línea 52. Interpretación aplicada: Pendiente de decisión sobre el idioma.
13. **Línea 41 de la versión actual:** "Debe basarse en OpenStreetMap" sustituye a DeepLab, pero OpenStreetMap es una fuente de datos, no una arquitectura, y las líneas 42 a 44 siguen pidiendo dilatación y ASPP. Interpretación aplicada: DeepLabV3+ entrenado con etiquetas de OpenStreetMap, hasta que el propietario decida si se elimina el modelo propio.
14. **Línea 52 de la versión actual:** "No pueden haber usuarios fuera de España" no dice si se refiere a la ubicación, la residencia o la cobertura del servicio, ni cómo se comprueba. Una red privada virtual puede ocultar la ubicación, así que no es posible garantizarlo por completo. Interpretación aplicada: Se limita la cobertura del servicio, sin bloquear conexiones extranjeras.
15. **Título `## País` previo a Marketing:** Sigue vacío y duplica el de la línea 51. Interpretación aplicada: Vale la sección de la línea 51.
16. **Línea 35 de la versión actual:** "No existan tiendas" no dice si es en toda España o en el área visible. Interpretación aplicada: En el área visible del mapa.
17. **Línea 42, "estado de liquidación":** en el boletín mercantil significa liquidación de la sociedad, no venta de existencias, y la dirección registral puede no ser la tienda. Interpretación aplicada: Tipo de liquidación `societaria`, con confianza baja, aviso en la ficha y moderación obligatoria.
18. **Línea 42, ubicación:** está en la sección del modelo de inteligencia artificial, pero consultar openMercantil no necesita ningún modelo. Interpretación aplicada: Un comando diario de Django, sin modelo y fuera de la ejecución exclusiva.
19. **Línea 42 frente a la sección Marketing:** prohibir el uso comercial choca con campañas de marketing y captación de comerciantes, que suelen tener fin comercial. Interpretación aplicada: Ninguna campaña usa datos de openMercantil; queda pendiente que el propietario confirme si las campañas son compatibles con el uso no comercial.
20. **Línea 8 frente a la orden de ejecutar `AGENTS.md`:** el `README.md` debía crearse al terminar `AGENTS.md`, que sigue en borrador porque no consta su aprobación. Interpretación aplicada: Se ejecuta y se crea `README.md`, pero `AGENTS.md` mantiene el estado de borrador hasta que el propietario lo apruebe de forma expresa.
21. **Líneas 137 a 154:** el texto de la metodología debe copiarse sin modificar y contiene erratas, como "DEVELOMENT" en el título de la sección. Interpretación aplicada: Se copia literalmente el texto entre comillas; el título de la sección del `README.md` no forma parte de la cita y se escribe sin la errata.
22. **"No ejecutes ningún modelo de IA, solo créalos":** no aclara si incluye las pruebas que cargan el modelo. Interpretación aplicada: No se ejecuta ninguna prueba ni comando que cargue un modelo; solo la prueba de exclusividad, que no carga ninguno.
