// Único punto de llamadas al servidor.
// 1. Todas las rutas cuelgan de /api/v1/ y del mismo origen.
// 2. El token contra falsificación de peticiones llega en el cuerpo de /sesion/
//    y se guarda solo en memoria; se envía en la cabecera X-CSRFToken.
// 3. Los errores se convierten en un mensaje legible, sin detalles internos.

const PATRON_UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
let tokenCsrf = null;

export class ErrorApi extends Error {
  constructor(mensaje, estado) {
    super(mensaje);
    this.estado = estado;
  }
}

export function mensajeDeError(datos, estado) {
  if (estado === 429) return "Demasiadas peticiones. Espera un momento.";
  if (estado >= 500) return "El servidor no está disponible ahora.";
  if (typeof datos?.detalle === "string") return datos.detalle;
  if (typeof datos?.detail === "string") return datos.detail;
  const primero = datos && Object.values(datos).flat().find((valor) => typeof valor === "string");
  return primero ?? "No se pudo completar la petición.";
}

async function peticion(ruta, { metodo = "GET", cuerpo, parametros, senal } = {}) {
  const url = new URL(`/api/v1/${ruta}`, window.location.origin);
  Object.entries(parametros ?? {}).forEach(([clave, valor]) => url.searchParams.set(clave, String(valor)));
  const cabeceras = { Accept: "application/json" };
  if (cuerpo !== undefined) cabeceras["Content-Type"] = "application/json";
  if (metodo !== "GET") {
    if (!tokenCsrf) await obtenerSesion();
    cabeceras["X-CSRFToken"] = tokenCsrf;
  }
  const respuesta = await fetch(url, {
    method: metodo,
    headers: cabeceras,
    body: cuerpo === undefined ? undefined : JSON.stringify(cuerpo),
    credentials: "same-origin",
    signal: senal,
  });
  const datos = await respuesta.json().catch(() => ({}));
  if (!respuesta.ok) throw new ErrorApi(mensajeDeError(datos, respuesta.status), respuesta.status);
  return datos;
}

async function conSesion(promesa) {
  const datos = await promesa;
  tokenCsrf = datos.csrf;
  return datos;
}

export function obtenerSesion() {
  return conSesion(peticion("cuentas/sesion/"));
}

export function iniciarSesion(usuario, contrasena) {
  return conSesion(peticion("cuentas/sesion/", { metodo: "POST", cuerpo: { usuario, contrasena } }));
}

export function cerrarSesion() {
  return conSesion(peticion("cuentas/sesion/", { metodo: "DELETE" }));
}

export async function tiendasEnArea(area, senal) {
  const datos = await peticion("tiendas/", { parametros: area, senal });
  return datos.tiendas;
}

export function detalleTienda(id) {
  if (!PATRON_UUID.test(id)) return Promise.reject(new ErrorApi("La tienda no existe.", 404));
  return peticion(`tiendas/${id}/`);
}

export function enviarReporte(reporte) {
  return peticion("reportes/", { metodo: "POST", cuerpo: reporte });
}

export function listarResenas(pagina = 1) {
  return peticion("resenas/", { parametros: { page: pagina } });
}

export function enviarResena(resena) {
  return peticion("resenas/", { metodo: "POST", cuerpo: resena });
}
