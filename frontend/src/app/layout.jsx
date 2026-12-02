// Estructura común: sesión compartida, barra de navegación, contenido y pie estático.
import { Link, Outlet } from "react-router";
import BarraNavegacion from "../components/BarraNavegacion.jsx";
import ProveedorSesion from "../components/ProveedorSesion.jsx";

export default function Layout() {
  return (
    <ProveedorSesion>
      <div className="flex min-h-screen flex-col">
        <BarraNavegacion />
        <main className="flex flex-1 flex-col">
          <Outlet />
        </main>
        <footer className="border-t border-neutral-200 px-4 py-3 text-center text-xs text-neutral-500">
          Uso no comercial · Solo España ·{" "}
          <Link to="/legal" className="underline">
            Condiciones y atribuciones
          </Link>
        </footer>
      </div>
    </ProveedorSesion>
  );
}
