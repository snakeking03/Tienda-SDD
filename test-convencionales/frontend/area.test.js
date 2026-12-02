// Pruebas de funciones puras del frontend. Se ejecutan con `npm test` desde frontend/.
import { areaDesdeLimites, esAreaDemasiadoGrande } from "../../frontend/src/lib/area.js";
import { mensajeDeError } from "../../frontend/src/lib/api.js";
import { esEnlaceSeguro, nivelConfianza } from "../../frontend/src/lib/textos.js";

describe("área visible", () => {
  it("convierte los límites del mapa en parámetros del servidor", () => {
    expect(areaDesdeLimites({ south: 40.1234567, west: -3.8, north: 40.5, east: -3.6 })).toEqual({
      sur: 40.12346,
      oeste: -3.8,
      norte: 40.5,
      este: -3.6,
    });
  });

  it("detecta un área demasiado grande", () => {
    expect(esAreaDemasiadoGrande({ sur: 36, oeste: -9, norte: 43, este: 3 })).toBe(true);
    expect(esAreaDemasiadoGrande({ sur: 40.3, oeste: -3.8, norte: 40.5, este: -3.6 })).toBe(false);
  });
});

describe("textos", () => {
  it("solo acepta enlaces https", () => {
    expect(esEnlaceSeguro("https://a.es")).toBe(true);
    expect(esEnlaceSeguro("javascript:alert(1)")).toBe(false);
  });

  it("clasifica la confianza", () => {
    expect(nivelConfianza(75)).toBe("alta");
    expect(nivelConfianza(40)).toBe("media");
    expect(nivelConfianza(15)).toBe("baja");
  });

  it("no expone errores internos del servidor", () => {
    expect(mensajeDeError({ detail: "traza interna" }, 500)).toBe("El servidor no está disponible ahora.");
    expect(mensajeDeError({ nombre: ["Obligatorio."] }, 400)).toBe("Obligatorio.");
  });
});
