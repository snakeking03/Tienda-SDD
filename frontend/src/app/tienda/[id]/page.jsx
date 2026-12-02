// Ficha de una tienda aprobada.
import { useEffect, useState } from "react";
import { useParams } from "react-router";
import Tarjeta from "../../../components/Tarjeta.jsx";
import { detalleTienda } from "../../../lib/api.js";
import { esEnlaceSeguro, nivelConfianza, TIPOS_LIQUIDACION } from "../../../lib/textos.js";

function Dato({ nombre, children }) {
  return (
    <div className="py-2">
      <dt className="text-sm text-neutral-500">{nombre}</dt>
      <dd className="text-base">{children}</dd>
    </div>
  );
}

export default function Tienda() {
  const { id } = useParams();
  const [tienda, setTienda] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    detalleTienda(id).then(setTienda).catch((e) => setError(e.message));
  }, [id]);

  if (error) return <Tarjeta titulo="Tienda no disponible">{error}</Tarjeta>;
  if (!tienda) return <Tarjeta>Cargando…</Tarjeta>;

  return (
    <Tarjeta titulo={tienda.nombre}>
      <dl className="divide-y divide-neutral-100">
        <Dato nombre="Tipo">{TIPOS_LIQUIDACION[tienda.tipo_liquidacion]}</Dato>
        <Dato nombre="Dirección">{tienda.direccion || "Sin dirección"}</Dato>
        <Dato nombre="Confianza en la ubicación">
          {nivelConfianza(tienda.confianza)} ({tienda.confianza} sobre 100)
        </Dato>
        {tienda.fecha_fin && <Dato nombre="Termina">{tienda.fecha_fin}</Dato>}
        {esEnlaceSeguro(tienda.enlace_evidencia) && (
          <Dato nombre="Evidencia">
            <a href={tienda.enlace_evidencia} target="_blank" rel="noopener noreferrer nofollow" className="underline">
              Ver fuente
            </a>
          </Dato>
        )}
      </dl>
      {tienda.tipo_liquidacion === "societaria" && (
        <p className="mt-4 rounded-lg bg-violet-50 p-3 text-sm text-violet-900">
          Esta empresa está en liquidación como sociedad. No garantiza una venta de existencias, y la dirección puede ser
          su domicilio social y no su tienda.
        </p>
      )}
      {tienda.atribucion && <p className="mt-4 text-xs text-neutral-500">{tienda.atribucion}</p>}
    </Tarjeta>
  );
}
