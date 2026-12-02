// Tiempo real por sondeo: pide las tiendas del área visible al cambiar el área
// y cada 15 segundos. Cancela la petición anterior para no mezclar respuestas.
import { useEffect, useState } from "react";
import { tiendasEnArea } from "../lib/api.js";
import { esAreaDemasiadoGrande, INTERVALO_SONDEO_MS } from "../lib/area.js";

export function useTiendasArea(area) {
  const [resultado, setResultado] = useState({ estado: "cargando", tiendas: [], error: null });

  useEffect(() => {
    if (!area) return undefined;
    if (esAreaDemasiadoGrande(area)) {
      setResultado({ estado: "demasiado_grande", tiendas: [], error: null });
      return undefined;
    }
    let controlador = null;

    async function cargar() {
      controlador?.abort();
      controlador = new AbortController();
      try {
        const tiendas = await tiendasEnArea(area, controlador.signal);
        setResultado({ estado: "listo", tiendas, error: null });
      } catch (error) {
        if (error.name !== "AbortError") setResultado({ estado: "error", tiendas: [], error: error.message });
      }
    }

    cargar();
    const temporizador = setInterval(cargar, INTERVALO_SONDEO_MS);
    return () => {
      clearInterval(temporizador);
      controlador?.abort();
    };
  }, [area]);

  return resultado;
}
