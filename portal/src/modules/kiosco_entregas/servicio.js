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
 * @returns {Promise<Array<{fecha_retiro: string, tipo_comida: string, menu: string, estado: string}>>}
 */
export async function buscarComidasAutorizadasPersona(id, filtros = {}) {
  const { data } = await cliente.get(`/authorized-meals/${id}`, { params: filtros, sinAviso: true })
  return data
}

/**
 * Listado paginado de comidas autorizadas. Hay que mandar al menos un filtro.
 *
 * @param {{fecha?: string, dni?: number, nya?: string, sector?: number, tipo_comida?: number, pagina?: number}} [filtros]
 * @returns {Promise<{total_registros: number, pagina_actual: number, por_pagina: number, total_paginas: number, comidas: Array}>}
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
export async function listarEntrega(idEntrega) {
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
