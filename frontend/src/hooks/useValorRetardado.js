// Devuelve el valor solo cuando deja de cambiar durante `retardo` milisegundos.
// Evita una petición por cada pequeño movimiento del mapa.
import { useEffect, useState } from "react";

export function useValorRetardado(valor, retardo = 500) {
  const [retardado, setRetardado] = useState(valor);
  useEffect(() => {
    const temporizador = setTimeout(() => setRetardado(valor), retardo);
    return () => clearTimeout(temporizador);
  }, [valor, retardo]);
  return retardado;
}
