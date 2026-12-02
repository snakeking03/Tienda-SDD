// Portada estática: no consulta al servidor.
import { Link } from "react-router";

const PUNTOS = [
  { icono: "🗺️", texto: "Tiendas en liquidación cerca de ti, en un mapa que se actualiza solo." },
  { icono: "🏢", texto: "Cada tienda se ajusta a su edificio con un modelo de visión propio." },
  { icono: "✅", texto: "Una persona revisa cada ficha antes de publicarla." },
  { icono: "🇪🇸", texto: "Cobertura: solo España." },
];

export default function Portada() {
  return (
    <section className="mx-auto max-w-3xl px-4 py-16">
      <h1 className="text-4xl font-semibold tracking-tight">Encuentra liquidaciones en tu ciudad</h1>
      <ul className="mt-8 space-y-3 text-lg text-neutral-700">
        {PUNTOS.map((punto) => (
          <li key={punto.texto}>
            {punto.icono} {punto.texto}
          </li>
        ))}
      </ul>
      <Link to="/mapa" className="mt-10 inline-block rounded-lg bg-black px-5 py-3 font-medium text-white hover:bg-neutral-800">
        Abrir el mapa
      </Link>
    </section>
  );
}
