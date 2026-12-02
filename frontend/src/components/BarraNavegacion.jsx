// Barra de navegación estática: negra con letras blancas. No consulta al servidor.
import { NavLink } from "react-router";

const ENLACES = [
  { ruta: "/mapa", texto: "Mapa" },
  { ruta: "/reportar", texto: "Reportar" },
  { ruta: "/resenas", texto: "Reseñas" },
  { ruta: "/cuenta", texto: "Cuenta" },
];

function claseEnlace({ isActive }) {
  return `rounded-md px-3 py-2 text-sm font-medium transition ${isActive ? "bg-white/15" : "hover:bg-white/10"}`;
}

export default function BarraNavegacion() {
  return (
    <nav className="bg-black text-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <NavLink to="/" className="text-lg font-semibold tracking-tight">
          🏷️ Tiendas en liquidación
        </NavLink>
        <div className="flex gap-1">
          {ENLACES.map((enlace) => (
            <NavLink key={enlace.ruta} to={enlace.ruta} className={claseEnlace}>
              {enlace.texto}
            </NavLink>
          ))}
        </div>
      </div>
    </nav>
  );
}
