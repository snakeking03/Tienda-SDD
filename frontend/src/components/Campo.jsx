// Campo de formulario con etiqueta. Acepta cualquier atributo de <input>.
export default function Campo({ etiqueta, ...atributos }) {
  return (
    <label className="mb-4 block text-sm font-medium text-neutral-700">
      {etiqueta}
      <input
        {...atributos}
        className="mt-1 block w-full rounded-lg border border-neutral-300 px-3 py-2 text-base focus:border-black focus:outline-none"
      />
    </label>
  );
}
