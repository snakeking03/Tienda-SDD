import { useCallback, useEffect, useMemo, useState } from "react";
import { ContextoSesion } from "../hooks/useSesion.js";
import { obtenerSesion } from "../lib/api.js";

export default function ProveedorSesion({ children }) {
  const [sesion, setSesion] = useState(null);

  const actualizar = useCallback((nueva) => setSesion(nueva), []);

  useEffect(() => {
    obtenerSesion()
      .then(setSesion)
      .catch(() => setSesion({ autenticado: false, usuario: null, es_moderador: false }));
  }, []);

  const valor = useMemo(() => ({ sesion, actualizar }), [sesion, actualizar]);
  return <ContextoSesion.Provider value={valor}>{children}</ContextoSesion.Provider>;
}
