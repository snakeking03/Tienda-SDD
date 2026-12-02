// Cálculos del área visible del mapa, sin dependencias de React.

// Rectángulo que contiene España, incluidas Canarias, Ceuta y Melilla.
// Incluye Portugal y parte de Marruecos: es solo una comodidad.
// La comprobación real la hace el servidor.
export const LIMITES_ESPANA = { south: 27.4, west: -18.4, north: 44.0, east: 4.6 };
export const CENTRO_INICIAL = { lat: 40.4168, lng: -3.7038 };
export const AMPLITUD_MAXIMA_GRADOS = 2;
export const INTERVALO_SONDEO_MS = 15000;

function redondear(valor) {
  return Math.round(valor * 1e5) / 1e5;
}

export function areaDesdeLimites(limites) {
  if (!limites) return null;
  return {
    sur: redondear(limites.south),
    oeste: redondear(limites.west),
    norte: redondear(limites.north),
    este: redondear(limites.east),
  };
}

export function esAreaDemasiadoGrande(area) {
  return area.norte - area.sur > AMPLITUD_MAXIMA_GRADOS || area.este - area.oeste > AMPLITUD_MAXIMA_GRADOS;
}
