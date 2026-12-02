# marketing

Agente local con Ollama y LangChain, y campañas con n8n.

## Archivos

1. **`modelo_lenguaje.py`:** conexión con Ollama solo en `127.0.0.1`, salida con formato validado y protección contra instrucciones escondidas en el texto externo.
2. **`agente_competidores.py`:** busca en SearXNG, descarga páginas que `robots.txt` permite, las clasifica y escribe `competidores/competidores.md`.
3. **`analisis_resenas.py`:** anonimiza reseñas, las agrupa en categorías y escribe `posibles_mejoras/mejoras_desde_resenas.md` sin copias literales.

## Uso

1. **Competidores:** `python -m marketing.agente_competidores`, desde la raíz del proyecto.
2. **Reseñas:** crear una tarea `analizar_resenas` en el panel de administración; la ejecuta `trabajador_ia`.

Ambos pasan por la ejecución exclusiva: si otro modelo está en marcha, esperan.

## Campañas de n8n

Opciones sugeridas en `AGENTS.md`, apartado 12.3:

1. **Aviso por ciudad:** boletín semanal de nuevas liquidaciones cercanas, con consentimiento.
2. **Captación de comerciantes:** invitación a publicar una liquidación propia.
3. **Mejora por reseñas:** aviso a quienes pidieron una función cuando esté disponible.

El flujo de n8n no existe todavía: se creará cuando el propietario elija una opción. Ninguna campaña usará datos de openMercantil.

## Estado

El código está escrito, pero no se ha ejecutado ningún modelo, por decisión del propietario.
