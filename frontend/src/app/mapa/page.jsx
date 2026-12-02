// Mapa dinámico.
// 1. El mapa avisa de cada cambio de límites; se espera a que dejen de cambiar.
// 2. El área resultante se sondea cada 15 segundos.
// 3. La barra bajo la navegación avisa si no hay tiendas o si la petición falló.
import { useMemo, useState } from "react";
import BarraAviso from "../../components/BarraAviso.jsx";
import Leyenda from "../../components/Leyenda.jsx";
import MapaTiendas from "../../components/MapaTiendas.jsx";
import { useTiendasArea } from "../../hooks/useTiendasArea.js";
import { useValorRetardado } from "../../hooks/useValorRetardado.js";
import { areaDesdeLimites } from "../../lib/area.js";

function Aviso({ estado, cantidad, error }) {
  if (estado === "error") return <BarraAviso tipo="error">{error}</BarraAviso>;
  if (estado === "demasiado_grande") return <BarraAviso>Acerca el mapa para ver las tiendas.</BarraAviso>;
  if (estado === "listo" && cantidad === 0) {
    return <BarraAviso>No hay tiendas en liquidación en esta zona.</BarraAviso>;
  }
  return null;
}

export default function Mapa() {
  const [limites, setLimites] = useState(null);
  const limitesEstables = useValorRetardado(limites);
  const area = useMemo(() => areaDesdeLimites(limitesEstables), [limitesEstables]);
  const { estado, tiendas, error } = useTiendasArea(area);

  return (
    <div className="flex flex-1 flex-col">
      <Aviso estado={estado} cantidad={tiendas.length} error={error} />
      <Leyenda />
      <div className="min-h-[70vh] flex-1">
        <MapaTiendas tiendas={tiendas} alCambiarLimites={setLimites} />
      </div>
    </div>
  );
}
