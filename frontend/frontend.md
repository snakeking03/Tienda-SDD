# frontend

Aplicación de una sola página con React 19, Vite 8 y Tailwind CSS 4. Las carpetas siguen el orden de Next.js dentro de `src/`.

## Estructura

1. **`src/app/`:** una carpeta por pantalla, cada una con su `page.jsx`. `rutas.jsx` declara las rutas y `layout.jsx` la estructura común.
2. **`src/components/`:** piezas visuales reutilizables, como la barra de navegación negra.
3. **`src/hooks/`:** lógica de estado reutilizable, como el sondeo de tiendas cada 15 segundos.
4. **`src/lib/`:** funciones sin React. `api.js` es el único punto de llamadas al servidor.

## Partes estáticas y dinámicas

1. **Estáticas:** portada, página legal y barra de navegación.
2. **Dinámicas:** mapa, ficha de tienda, reportes, reseñas y cuenta.

## Comandos

1. **`npm install --ignore-scripts`:** instala dependencias sin ejecutar sus guiones.
2. **`npm run dev`:** servidor de desarrollo en `127.0.0.1:5173`, que reenvía `/api/` a Django.
3. **`npm run build`:** compila en `dist/` con la política de seguridad de contenido.
4. **`npm test`:** ejecuta las pruebas de `test-convencionales/frontend/`.

## Variables

Copia `.env.ejemplo` como `.env` y añade la clave de Google Maps, restringida por dominio en la consola de Google.
