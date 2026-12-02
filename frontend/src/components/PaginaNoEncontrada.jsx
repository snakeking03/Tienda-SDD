import { Link } from "react-router";
import Tarjeta from "./Tarjeta.jsx";

export default function PaginaNoEncontrada() {
  return (
    <Tarjeta titulo="Página no encontrada">
      <Link to="/" className="underline">
        Volver a la portada
      </Link>
    </Tarjeta>
  );
}
