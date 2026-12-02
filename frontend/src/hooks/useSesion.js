import { createContext, useContext } from "react";

export const ContextoSesion = createContext(null);

// Devuelve { sesion, actualizar }. `sesion` es null mientras se consulta.
export function useSesion() {
  const valor = useContext(ContextoSesion);
  if (!valor) throw new Error("useSesion debe usarse dentro de ProveedorSesion.");
  return valor;
}
