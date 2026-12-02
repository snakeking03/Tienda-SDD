# modelo

DeepLabV3+ ligero para delimitar edificios en ortofotos. Se crea y se entrena en local, en la RTX 3090.

## Archivos

1. **`arquitectura.py`:** codificador MobileNetV3-Large, ASPP con tasas 6, 12 y 18, decodificador y 3 clases.
2. **`perdidas.py`:** entropía cruzada más Dice, e intersección sobre unión por clase.
3. **`datos.py`:** recortes de 512 × 512 con giros, volteos y cambios de brillo y contraste.
4. **`etiquetas_osm.py`:** genera máscaras desde edificios de OpenStreetMap.
5. **`entrenar.py`:** bucle de entrenamiento con precisión mixta y AdamW.
6. **`inferir.py`:** recorre una ortofoto en recortes solapados y devuelve polígonos geográficos.
7. **`huella.py`:** huella SHA-256 de los pesos y carga con `weights_only=True`.
8. **`ejecucion_exclusiva.py`:** bloqueo del sistema operativo que impide ejecutar dos modelos a la vez.

## Flujo

1. Descargar ortofotos con licencia comprobada, en un sistema de coordenadas en metros, y los edificios de OpenStreetMap en GeoJSON.
2. `python -m modelo.etiquetas_osm ortofoto.tif edificios.geojson mascara.tif`.
3. Colocar los pares en `datos/entrenamiento/` y `datos/validacion/`.
4. `python -m modelo.entrenar --datos datos`. Al terminar, imprime la huella del mejor punto de control.
5. Copiar esa huella en la variable `HUELLA_PESOS_MODELO`. Sin ella, el trabajador no carga los pesos.

## Estado

El código está escrito y su sintaxis comprobada, pero no se ha ejecutado, por decisión del propietario. Las pruebas de `test-modelos-IA/` lo validarán en la tarjeta gráfica.
