// Formulario de reporte. El servidor geocodifica, comprueba España y deja la
// tienda pendiente de moderación.
import { useState } from "react";
import Boton from "../../components/Boton.jsx";
import Campo from "../../components/Campo.jsx";
import RequiereSesion from "../../components/RequiereSesion.jsx";
import Tarjeta from "../../components/Tarjeta.jsx";
import { enviarReporte } from "../../lib/api.js";

const VACIO = { nombre: "", direccion: "", fecha_fin: "", enlace_evidencia: "" };

function FormularioReporte() {
  const [datos, setDatos] = useState(VACIO);
  const [mensaje, setMensaje] = useState(null);
  const [enviando, setEnviando] = useState(false);

  function cambiar(evento) {
    setDatos({ ...datos, [evento.target.name]: evento.target.value });
  }

  async function enviar(evento) {
    evento.preventDefault();
    setEnviando(true);
    try {
      await enviarReporte({ ...datos, fecha_fin: datos.fecha_fin || null });
      setDatos(VACIO);
      setMensaje("Gracias. El reporte queda pendiente de revisión.");
    } catch (error) {
      setMensaje(error.message);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={enviar}>
      <Campo etiqueta="Nombre de la tienda" name="nombre" value={datos.nombre} onChange={cambiar} maxLength={150} required />
      <Campo etiqueta="Dirección en España" name="direccion" value={datos.direccion} onChange={cambiar} maxLength={250} required />
      <Campo etiqueta="Fecha de fin (opcional)" name="fecha_fin" type="date" value={datos.fecha_fin} onChange={cambiar} />
      <Campo
        etiqueta="Enlace de evidencia (opcional, https)"
        name="enlace_evidencia"
        type="url"
        value={datos.enlace_evidencia}
        onChange={cambiar}
        maxLength={500}
        pattern="https://.*"
      />
      <Boton type="submit" disabled={enviando}>
        Enviar reporte
      </Boton>
      {mensaje && <p className="mt-4 text-sm text-neutral-700">{mensaje}</p>}
    </form>
  );
}

export default function Reportar() {
  return (
    <Tarjeta titulo="Reportar una liquidación">
      <RequiereSesion>
        <FormularioReporte />
      </RequiereSesion>
    </Tarjeta>
  );
}
