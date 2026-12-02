export default function Tarjeta({ titulo, children }) {
  return (
    <section className="mx-auto my-8 max-w-2xl rounded-2xl border border-neutral-200 bg-white p-6 shadow-sm">
      {titulo && <h1 className="mb-4 text-2xl font-semibold tracking-tight">{titulo}</h1>}
      {children}
    </section>
  );
}
