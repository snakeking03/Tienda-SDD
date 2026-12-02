# infraestructura

Servicios locales con Docker Compose. Todos se publican solo en `127.0.0.1`.

## Servicios

1. **`mysql`:** MySQL 8.4 con usuario propio para la aplicación.
2. **`mongo`:** MongoDB 8.0 con autenticación.
3. **`ollama`:** modelos de lenguaje locales, con un modelo cargado como máximo y descarga al terminar.
4. **`searxng`:** buscador local para el agente de competidores.
5. **`n8n`:** solo con el perfil `n8n`, y solo si se fija una versión corregida.

## Uso

1. Copiar `.env.ejemplo` como `.env` y rellenar cada valor.
2. `docker compose --env-file .env up -d`.
3. Cargar las variables en la terminal de Django: `set -a; source infraestructura/.env; set +a`.

## Pendiente

Ollama trae por defecto la versión 0.17.1, que corrige CVE-2026-7482. Antes de arrancarlo, súbela a la última publicada.
