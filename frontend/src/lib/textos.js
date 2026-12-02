// Textos compartidos entre componentes.

export const TIPOS_LIQUIDACION = {
  existencias: "Liquidación de existencias",
  societaria: "Empresa en liquidación según el boletín mercantil",
};

export function nivelConfianza(confianza) {
  if (confianza >= 70) return "alta";
  if (confianza >= 35) return "media";
  return "baja";
}

export function esEnlaceSeguro(enlace) {
  return typeof enlace === "string" && enlace.startsWith("https://");
}
