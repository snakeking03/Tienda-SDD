# test-modelos-IA

Comprueban dispositivo, parámetros, entrenamiento y exclusividad.

## Archivos

1. **`test_dispositivo.py`:** `device` debe ser `cuda`. Falla si cae en procesador.
2. **`test_parametros.py`:** menos de 10 millones de parámetros, tasas 6, 12 y 18, 3 clases, paso de salida 16 y forma de salida.
3. **`test_entrenamiento.py`:** la pérdida baja a menos de la mitad al sobreajustar un lote, y guardar y cargar da el mismo resultado.
4. **`test_exclusividad.py`:** dos ejecuciones no coexisten, la espera tiene tiempo máximo y el bloqueo se libera si el proceso se cae.

## Uso

`python -m pytest`, desde esta carpeta y en la máquina con la RTX 3090.

## Estado

Solo se ha ejecutado `test_exclusividad.py`, que no carga ningún modelo. El resto ejecuta el modelo y queda pendiente, por decisión del propietario.
