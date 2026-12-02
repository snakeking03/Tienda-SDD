// Configuración de Vite.
// 1. React y Tailwind CSS como extensiones.
// 2. En desarrollo, `/api/` se reenvía a Django: mismo origen para cookies y token.
// 3. En la compilación, se añade la política de seguridad de contenido al HTML.
//    En desarrollo no, porque Vite inyecta código en línea para recargar en caliente.
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const POLITICA_CONTENIDO = [
  "default-src 'self'",
  "script-src 'self' https://*.googleapis.com https://*.gstatic.com https://*.google.com",
  "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
  "img-src 'self' data: blob: https://*.googleapis.com https://*.gstatic.com https://*.google.com https://*.ggpht.com",
  "font-src https://fonts.gstatic.com",
  "connect-src 'self' https://*.googleapis.com https://*.google.com https://*.gstatic.com data: blob:",
  "worker-src blob:",
  "object-src 'none'",
  "base-uri 'none'",
].join("; ");

function politicaSeguridadContenido() {
  return {
    name: "politica-seguridad-contenido",
    apply: "build",
    transformIndexHtml(html) {
      return html.replace(
        "<head>",
        `<head>\n    <meta http-equiv="Content-Security-Policy" content="${POLITICA_CONTENIDO}" />`,
      );
    },
  };
}

export default defineConfig({
  plugins: [react(), tailwindcss(), politicaSeguridadContenido()],
  server: {
    host: "127.0.0.1",
    proxy: { "/api": { target: "http://127.0.0.1:8000", changeOrigin: false } },
  },
  // Las pruebas viven en test-convencionales/, fuera de esta carpeta.
  test: { environment: "node", globals: true, dir: "..", include: ["test-convencionales/frontend/**/*.test.js"] },
});
