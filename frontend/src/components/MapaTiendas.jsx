// Mapa base de Google: solo muestra. Las tiendas llegan del servidor propio.
// El movimiento se limita al rectángulo de España como comodidad.
import { AdvancedMarker, APIProvider, Map, Pin } from "@vis.gl/react-google-maps";
import { useNavigate } from "react-router";
import { CENTRO_INICIAL, LIMITES_ESPANA } from "../lib/area.js";

const CLAVE = import.meta.env.VITE_GOOGLE_MAPS_API_KEY;
const ID_MAPA = import.meta.env.VITE_GOOGLE_MAPS_MAP_ID || "DEMO_MAP_ID";
const COLORES = { existencias: "#16a34a", societaria: "#7c3aed" };

export default function MapaTiendas({ tiendas, alCambiarLimites }) {
  const navegar = useNavigate();

  if (!CLAVE) {
    return <p className="p-6 text-center text-neutral-600">Falta la clave de Google Maps en VITE_GOOGLE_MAPS_API_KEY.</p>;
  }

  return (
    <APIProvider apiKey={CLAVE} language="es" region="ES">
      <Map
        mapId={ID_MAPA}
        defaultCenter={CENTRO_INICIAL}
        defaultZoom={14}
        minZoom={6}
        restriction={{ latLngBounds: LIMITES_ESPANA, strictBounds: false }}
        gestureHandling="greedy"
        onCameraChanged={(evento) => alCambiarLimites(evento.detail.bounds)}
        className="h-full w-full"
      >
        {tiendas.map((tienda) => (
          <AdvancedMarker
            key={tienda.id}
            position={{ lat: Number(tienda.latitud), lng: Number(tienda.longitud) }}
            title={tienda.nombre}
            onClick={() => navegar(`/tienda/${tienda.id}`)}
          >
            <Pin background={COLORES[tienda.tipo_liquidacion]} borderColor="#000" glyphColor="#fff" />
          </AdvancedMarker>
        ))}
      </Map>
    </APIProvider>
  );
}
