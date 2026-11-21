/**
 * Estado de cada comida de una persona en el kiosco.
 *
 * Sale del estado real de la solicitud de esa comida para hoy (GET /meal-requests):
 * - pendiente: autorizada y todavía sin entregar (la única que se puede entregar).
 * - entregada: autorizada y ya entregada.
 * - no-autorizada: hubo una solicitud y el Servicio de Alimentación la rechazó.
 * - por-autorizar: hubo una solicitud y todavía no se revisó.
 * - sin-pedido: no hay ninguna solicitud para esa comida.
 *
 * Cada estado se muestra con ícono y texto además del color, para que se distinga aunque
 * no se perciban los colores.
 */
export const ESTADOS = Object.freeze({
  pendiente: { texto: 'Autorizada', icono: 'reloj', clase: 'estado-pendiente' },
  entregada: { texto: 'Entregada', icono: 'check', clase: 'estado-entregada' },
  'no-autorizada': { texto: 'No autorizada', icono: 'cerrar', clase: 'estado-no-autorizada' },
  'por-autorizar': { texto: 'Por autorizar', icono: 'reloj', clase: 'estado-por-autorizar' },
  'sin-pedido': { texto: 'Sin pedido', icono: 'menos', clase: 'estado-sin-pedido' },
})

/**
 * Estado de una comida para una persona.
 *
 * @param {{comidas: Record<number, {entregada: boolean, estado: string}>}} persona - persona agrupada.
 * @param {number|null} idTipoComida - id del tipo de comida en la API.
 * @returns {'pendiente'|'entregada'|'no-autorizada'|'por-autorizar'|'sin-pedido'} el estado.
 */
export function estadoDeComida(persona, idTipoComida) {
  const comida = persona.comidas[idTipoComida]
  if (!comida) return 'sin-pedido'
  if (comida.estado === 'rechazado') return 'no-autorizada'
  if (comida.estado === 'confirmado') return 'por-autorizar'
  return comida.entregada ? 'entregada' : 'pendiente'
}
