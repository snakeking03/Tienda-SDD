// Sesión del usuario. Las cuentas las crea el administrador.
import { useState } from "react";
import Boton from "../../components/Boton.jsx";
import Campo from "../../components/Campo.jsx";
import Tarjeta from "../../components/Tarjeta.jsx";
import { useSesion } from "../../hooks/useSesion.js";
import { cerrarSesion, iniciarSesion } from "../../lib/api.js";

function FormularioInicio({ alEntrar }) {
  const [usuario, setUsuario] = useState("");
  const [contrasena, setContrasena] = useState("");
  const [error, setError] = useState(null);

  async function enviar(evento) {
    evento.preventDefault();
    try {
      alEntrar(await iniciarSesion(usuario, contrasena));
    } catch (e) {
      setError(e.message);
    } finally {
      setContrasena("");
    }
  }

  return (
    <form onSubmit={enviar}>
      <Campo etiqueta="Usuario" value={usuario} onChange={(e) => setUsuario(e.target.value)} autoComplete="username" required />
      <Campo
        etiqueta="Contraseña"
        type="password"
        value={contrasena}
        onChange={(e) => setContrasena(e.target.value)}
        autoComplete="current-password"
        required
      />
      <Boton type="submit">Iniciar sesión</Boton>
      {error && <p className="mt-4 text-sm text-red-700">{error}</p>}
    </form>
  );
}

export default function Cuenta() {
  const { sesion, actualizar } = useSesion();

  if (!sesion) return <Tarjeta>Cargando…</Tarjeta>;
  if (!sesion.autenticado) {
    return (
      <Tarjeta titulo="Iniciar sesión">
        <FormularioInicio alEntrar={actualizar} />
      </Tarjeta>
    );
  }
  return (
    <Tarjeta titulo="Tu cuenta">
      <p className="mb-4">
        Sesión iniciada como <strong>{sesion.usuario}</strong>
        {sesion.es_moderador && " · moderador"}.
      </p>
      <Boton onClick={() => cerrarSesion().then(actualizar)}>Cerrar sesión</Boton>
    </Tarjeta>
  );
}
