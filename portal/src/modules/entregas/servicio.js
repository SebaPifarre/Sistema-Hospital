/**
 * Llamadas a la API de comidas autorizadas y entregas.
 *
 * Las URLs tienen que coincidir exactamente con las rutas de Flask, con o sin barra
 * final: si no, Flask responde 308 y redirige a una URL absoluta con el host interno
 * del proxy (por ej. http://backend:5000), que el navegador no puede usar.
 *
 * Cada función devuelve directamente el contenido útil de la respuesta (no la
 * respuesta de axios). Los errores ya llegan con la forma { status, detalle, campo }
 * de @/api/cliente.
 */
import cliente from '@/api/cliente'

/**
 * Comidas autorizadas de una persona en una fecha.
 *
 * @param {number} id - person_id (id del personal).
 * @param {{fecha?: string}} [filtros] - fecha en formato AAAA-MM-DD (por defecto, hoy).
 * @returns {Promise<Array<{fecha_retiro: string, id_tipo_comida: number, tipo_comida: string,
 *   menu: string, estado: string, ya_entregada: boolean}>>}
 */
export async function buscarComidasAutorizadasPersona(id, filtros = {}) {
  const { data } = await cliente.get(`/authorized-meals/${id}`, { params: filtros, sinAviso: true })
  return data
}

/**
 * Listado paginado de comidas autorizadas. Hay que mandar al menos un filtro.
 *
 * @param {{fecha_desde?: string, fecha_hasta?: string, dni?: number, nya?: string, sector?: number, tipo_comida?: number, pagina?: number}} [filtros] - las fechas van juntas (AAAA-MM-DD).
 * @returns {Promise<{total_registros: number, pagina_actual: number, por_pagina: number,
 *   total_paginas: number, comidas: Array<{fecha_retiro: string, tipo_comida: number,
 *   estado: string, ya_entregada: boolean, sector_id: number, menu: {id: number, nombre: string},
 *   persona: {id: number, dni: string, nombre: string, apellido: string, sector_id: number}}>}>}
 */
export async function buscarComidasAutorizadas(filtros = {}) {
  const { data } = await cliente.get('/authorized-meals/', { params: filtros, sinAviso: true })
  return data
}

/**
 * Registra una entrega. El menú de cada persona lo toma el servidor de su solicitud autorizada.
 *
 * @param {{
 *   personas: number[],
 *   id_tipo_comida: number,
 *   responsable?: {person_id: number} | {dni: string, nombre: string, apellido: string}
 * }} entrega - el responsable es obligatorio si hay más de una persona; con una sola,
 *   esa persona es el responsable por defecto.
 * @returns {Promise<object>} la entrega creada (mismo formato que obtenerEntrega).
 */
export async function crearEntrega(entrega) {
  const { data } = await cliente.post('/deliveries/', entrega, { sinAviso: true })
  return data.data
}

/**
 * Detalle de una entrega: responsable (personal o tercero) y personas con su menú.
 *
 * @param {number} idEntrega
 * @returns {Promise<object>}
 */
export async function obtenerEntrega(idEntrega) {
  const { data } = await cliente.get(`/deliveries/${idEntrega}/`)
  return data.data
}

/**
 * Listado paginado de entregas (por defecto, las de hoy).
 *
 * @param {{fecha?: string, id_sector?: number, tipo_comida_id?: number, page?: number, por_pagina?: number}} [filtros]
 * @returns {Promise<{total: number, page: number, por_pagina: number, entregas: Array}>}
 */
export async function listarEntregas(filtros = {}) {
  const { data } = await cliente.get('/deliveries/', { params: filtros })
  return data
}

/**
 * Resumen de comidas autorizadas contra entregadas, por tipo de comida y menú.
 * Sin fecha ni tipo de comida, usa el día de hoy.
 *
 * @param {{fecha?: string, tipo_comida_id?: number, id_sector?: number}} [filtros]
 * @returns {Promise<{fecha: string|null, resumen: Array, total_autorizadas: number, total_entregadas: number}>}
 */
export async function resumenDelDia(filtros = {}) {
  const { data } = await cliente.get('/deliveries/summary/', { params: filtros })
  return data.data
}

/**
 * Sectores con comidas autorizadas todavía sin entregar, de mayor a menor cantidad.
 *
 * @param {{tipo_comida: number, fecha?: string}} filtros - el tipo de comida es obligatorio;
 *   la fecha (AAAA-MM-DD) es hoy si no se manda.
 * @returns {Promise<Array<{id: number, nombre: string, pendientes: number}>>}
 */
export async function listarSectoresPendientes(filtros) {
  const { data } = await cliente.get('/authorized-meals/sectores-pendientes', {
    params: filtros,
    sinAviso: true,
  })
  return data
}

/**
 * Busca personal registrado (haya o no comidas autorizadas), por DNI o por nombre.
 *
 * Sirve para encontrar a una persona que existe pero no tiene ninguna comida autorizada,
 * que GET /authorized-meals no devuelve.
 *
 * @param {{dni?: string, texto?: string, estado?: 'activo'|'inactivo'}} filtros - dni (puede
 *   coincidir por el principio), texto (parte del nombre o apellido) y estado.
 * @returns {Promise<Array<{id: number, dni: number, nombre: string, apellido: string,
 *   sector: {id: number, nombre: string}|null}>>} la primera página de resultados.
 */
export async function buscarPersonal(filtros) {
  const { data } = await cliente.get('/personal', { params: filtros, sinAviso: true })
  return data.data
}

/**
 * Solicitudes de comida de las personas, en el estado que se pida.
 *
 * Es la versión general de buscarComidasAutorizadas: acepta los mismos filtros y suma "estado".
 * Cada comida trae el estado real de su solicitud, así se distingue una comida rechazada
 * (no autorizada) de una pendiente de autorización o de una que nunca se pidió (no aparece).
 *
 * @param {{estado?: string, fecha_desde?: string, fecha_hasta?: string, dni?: number, nya?: string,
 *   sector?: number, tipo_comida?: number, pagina?: number}} filtros - estado es autorizado,
 *   confirmado, rechazado (también varios separados por coma) o todos, que es el valor por defecto.
 *   Hay que mandar al menos un filtro; las fechas van juntas (AAAA-MM-DD).
 * @returns {Promise<{total_registros: number, pagina_actual: number, por_pagina: number,
 *   total_paginas: number, comidas: Array<{fecha_retiro: string, tipo_comida: number,
 *   estado: 'autorizado'|'confirmado'|'rechazado', ya_entregada: boolean, sector_id: number,
 *   menu: {id: number, nombre: string},
 *   persona: {id: number, dni: string, nombre: string, apellido: string, sector_id: number}}>}>}
 */
export async function buscarSolicitudes(filtros) {
  const { data } = await cliente.get('/meal-requests/', { params: filtros, sinAviso: true })
  return data
}

/**
 * Anula una entrega cargada por error. No se borra: queda marcada como anulada y las comidas
 * vuelven a quedar pendientes de entrega. Solo la puede anular quien la registró, el mismo día.
 *
 * @param {number} idEntrega - id de la entrega.
 * @returns {Promise<object>} la entrega anulada (con anulada: true).
 * @throws {{status: number, detalle: string}} 403 si la registró otro usuario, 404 si no existe,
 *   409 si ya estaba anulada o no es de hoy.
 */
export async function anularEntrega(idEntrega) {
  const { data } = await cliente.post(`/deliveries/${idEntrega}/cancel/`, null, { sinAviso: true })
  return data.data
}

/**
 * Límites que tiene que respetar quien registra entregas.
 *
 * @returns {Promise<{max_personas: number}>} la cantidad máxima de personas por entrega.
 */
export async function obtenerConfiguracionEntregas() {
  const { data } = await cliente.get('/deliveries/config/', { sinAviso: true })
  return data
}
