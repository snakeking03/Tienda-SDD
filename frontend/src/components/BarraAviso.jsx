// Barra que va justo debajo de la barra de navegación.
// Tipos: "info" para avisos como "no hay tiendas" y "error" para fallos.
const ESTILOS = {
  info: "bg-amber-100 text-amber-900 border-amber-200",
  error: "bg-red-100 text-red-900 border-red-200",
};

export default function BarraAviso({ tipo = "info", children }) {
  return (
    <div role={tipo === "error" ? "alert" : "status"} className={`border-b px-4 py-2 text-center text-sm ${ESTILOS[tipo]}`}>
      {children}
    </div>
  );
}
