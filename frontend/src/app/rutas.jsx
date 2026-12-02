// Tabla de rutas. Vite no enruta por carpetas, así que cada ruta se declara aquí
// y apunta a la carpeta con el mismo nombre dentro de src/app/.
import { Route, Routes } from "react-router";
import PaginaNoEncontrada from "../components/PaginaNoEncontrada.jsx";
import Cuenta from "./cuenta/page.jsx";
import Layout from "./layout.jsx";
import Legal from "./legal/page.jsx";
import Mapa from "./mapa/page.jsx";
import Portada from "./page.jsx";
import Reportar from "./reportar/page.jsx";
import Resenas from "./resenas/page.jsx";
import Tienda from "./tienda/[id]/page.jsx";

export default function Rutas() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Portada />} />
        <Route path="mapa" element={<Mapa />} />
        <Route path="tienda/:id" element={<Tienda />} />
        <Route path="reportar" element={<Reportar />} />
        <Route path="resenas" element={<Resenas />} />
        <Route path="cuenta" element={<Cuenta />} />
        <Route path="legal" element={<Legal />} />
        <Route path="*" element={<PaginaNoEncontrada />} />
      </Route>
    </Routes>
  );
}
