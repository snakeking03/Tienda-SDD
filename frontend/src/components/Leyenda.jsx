import { TIPOS_LIQUIDACION } from "../lib/textos.js";

export default function Leyenda() {
  return (
    <ul className="flex flex-wrap gap-4 px-4 py-2 text-xs text-neutral-700">
      <li>🟢 {TIPOS_LIQUIDACION.existencias}</li>
      <li>🟣 {TIPOS_LIQUIDACION.societaria}</li>
    </ul>
  );
}
