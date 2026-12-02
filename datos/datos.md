# datos

Datos locales. Todo, salvo este archivo, queda fuera del control de versiones.

## Estructura esperada

1. **`entrenamiento/ortofotos/` y `entrenamiento/mascaras/`:** pares con el mismo nombre de archivo para entrenar.
2. **`validacion/ortofotos/` y `validacion/mascaras/`:** misma estructura para validar.
3. **`ortofotos/`:** zonas que el trabajador segmenta. Solo acepta nombres de archivo simples terminados en `.tif`.
4. **`pesos/`:** puntos de control del modelo y su archivo `.sha256`.
5. **`.bloqueo_modelos`:** archivo del bloqueo de ejecución exclusiva.

## Licencias

Antes de guardar una fuente aquí, comprueba su licencia y anótala junto al archivo.
