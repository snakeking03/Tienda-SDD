// Condiciones de uso y atribuciones. Página estática.
import Tarjeta from "../../components/Tarjeta.jsx";

const CONDICIONES = [
  "Uso no comercial. Está prohibido usar este servicio o sus datos con fines comerciales.",
  "El servicio cubre solo tiendas situadas en España.",
  "Una persona revisa cada ficha antes de publicarla. Aun así, la información puede contener errores; compruébala antes de desplazarte.",
  "Una empresa en liquidación según el boletín mercantil está cerrando como sociedad. Eso no garantiza una venta de existencias.",
  "No se publican datos de personas físicas. Las reseñas se muestran sin autor.",
];

const ATRIBUCIONES = [
  "Mapa base: Google Maps.",
  "Edificios y direcciones: © colaboradores de OpenStreetMap, con licencia ODbL.",
  "Empresas en liquidación: basado en datos de la Agencia Estatal Boletín Oficial del Estado, a través de openMercantil, con licencia CC BY 4.0. No es una fuente oficial.",
];

export default function Legal() {
  return (
    <Tarjeta titulo="Condiciones y atribuciones">
      <h2 className="mt-2 text-lg font-semibold">Condiciones de uso</h2>
      <ol className="mt-2 list-decimal space-y-2 pl-5 text-neutral-800">
        {CONDICIONES.map((texto) => (
          <li key={texto}>{texto}</li>
        ))}
      </ol>
      <h2 className="mt-6 text-lg font-semibold">Atribuciones</h2>
      <ol className="mt-2 list-decimal space-y-2 pl-5 text-neutral-800">
        {ATRIBUCIONES.map((texto) => (
          <li key={texto}>{texto}</li>
        ))}
      </ol>
    </Tarjeta>
  );
}
