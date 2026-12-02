# test-convencionales

Comprueban que el código esté bien escrito y haga lo que dice `AGENTS.md`.

## Archivos

1. **`test_api.py`:** rutas públicas, reportes, moderación y reseñas.
2. **`test_openmercantil.py`:** filtro de actos, filtro de comercio, exclusión de personas y presupuesto diario, con respuestas simuladas.
3. **`test_cobertura.py`:** ciudades dentro y fuera de España con el contorno real. Necesita MongoDB con el contorno cargado; si no, se omite.
4. **`test_marketing.py`:** anonimización, detección de copias literales y escritura de enlaces. No usa el modelo.
5. **`frontend/area.test.js`:** funciones puras del frontend.
6. **`dobles.py`:** sustituye MongoDB y Nominatim para que las pruebas no salgan a la red.

## Uso

1. **Python:** `python -m pytest`, desde esta carpeta.
2. **JavaScript:** `npm test`, desde `frontend/`.
