export default function Boton({ children, ...atributos }) {
  return (
    <button
      {...atributos}
      className="rounded-lg bg-black px-4 py-2 text-sm font-medium text-white transition hover:bg-neutral-800 disabled:opacity-50"
    >
      {children}
    </button>
  );
}
