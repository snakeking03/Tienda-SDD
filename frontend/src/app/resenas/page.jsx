// Reseñas de la aplicación: lectura pública y escritura con sesión.
import { useCallback, useEffect, useState } from "react";
import Boton from "../../components/Boton.jsx";
import RequiereSesion from "../../components/RequiereSesion.jsx";
import Tarjeta from "../../components/Tarjeta.jsx";
import { enviarResena, listarResenas } from "../../lib/api.js";

function FormularioResena({ alPublicar }) {
  const [texto, setTexto] = useState("");
  const [puntuacion, setPuntuacion] = useState(5);
  const [mensaje, setMensaje] = useState(null);

  async function enviar(evento) {
    evento.preventDefault();
    try {
      await enviarResena({ texto, puntuacion: Number(puntuacion) });
      setTexto("");
      setMensaje("Reseña publicada.");
      alPublicar();
    } catch (error) {
      setMensaje(error.message);
    }
  }

  return (
    <form onSubmit={enviar} className="mb-8">
      <label className="mb-4 block text-sm font-medium text-neutral-700">
        Tu opinión sobre la aplicación
        <textarea
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          maxLength={1000}
          required
          rows={4}
          className="mt-1 block w-full rounded-lg border border-neutral-300 px-3 py-2"
        />
      </label>
      <label className="mb-4 block text-sm font-medium text-neutral-700">
        Puntuación
        <select
          value={puntuacion}
          onChange={(e) => setPuntuacion(e.target.value)}
          className="ml-2 rounded-lg border border-neutral-300 px-2 py-1"
        >
          {[5, 4, 3, 2, 1].map((valor) => (
            <option key={valor} value={valor}>
              {"⭐".repeat(valor)}
            </option>
          ))}
        </select>
      </label>
      <Boton type="submit">Publicar</Boton>
      {mensaje && <p className="mt-2 text-sm text-neutral-700">{mensaje}</p>}
    </form>
  );
}

export default function Resenas() {
  const [resenas, setResenas] = useState([]);
  const [error, setError] = useState(null);

  const cargar = useCallback(() => {
    listarResenas()
      .then((datos) => setResenas(datos.results))
      .catch((e) => setError(e.message));
  }, []);

  useEffect(cargar, [cargar]);

  return (
    <Tarjeta titulo="Reseñas">
      <RequiereSesion>
        <FormularioResena alPublicar={cargar} />
      </RequiereSesion>
      {error && <p className="text-red-700">{error}</p>}
      <ul className="mt-6 space-y-4">
        {resenas.map((resena) => (
          <li key={resena.id} className="rounded-lg border border-neutral-100 p-3">
            <p className="text-sm">{"⭐".repeat(resena.puntuacion)}</p>
            <p className="mt-1 whitespace-pre-line text-neutral-800">{resena.texto}</p>
          </li>
        ))}
      </ul>
    </Tarjeta>
  );
}
