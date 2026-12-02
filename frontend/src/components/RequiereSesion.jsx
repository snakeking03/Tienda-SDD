// Muestra el contenido solo con sesión iniciada. La protección real está en el servidor.
import { Link } from "react-router";
import { useSesion } from "../hooks/useSesion.js";

export default function RequiereSesion({ children }) {
  const { sesion } = useSesion();
  if (!sesion) return <p className="text-neutral-500">Cargando…</p>;
  if (!sesion.autenticado) {
    return (
      <p className="text-neutral-700">
        Necesitas{" "}
        <Link to="/cuenta" className="underline">
          iniciar sesión
        </Link>
        .
      </p>
    );
  }
  return children;
}
