/**
 * Estado de cada comida de una persona en el kiosco, y agrupación de los resultados
 * de GET /authorized-meals (una fila por comida autorizada) en una persona por ficha.
 */

/**
 * Cómo se muestra cada estado. Siempre con ícono y texto además del color, para que se
 * distinga aunque no se perciban los colores.
 */
export const ESTADOS = Object.freeze({
  pendiente: { texto: 'Autorizada', icono: 'reloj', clase: 'estado-pendiente' },
  entregada: { texto: 'Entregada', icono: 'check', clase: 'estado-entregada' },
  'no-autorizada': { texto: 'No autorizada', icono: 'menos', clase: 'estado-no-autorizada' },
})

/**
 * Estado de una comida para una persona.
 *
 * El listado solo trae las comidas autorizadas: una que no figura es "no autorizada".
 *
 * @param {{comidas: Record<number, {entregada: boolean}>}} persona - persona agrupada.
 * @param {number|null} idTipoComida - id del tipo de comida en la API.
 * @returns {'pendiente'|'entregada'|'no-autorizada'} el estado.
 */
export function estadoDeComida(persona, idTipoComida) {
  const comida = persona.comidas[idTipoComida]
  if (!comida) return 'no-autorizada'
  return comida.entregada ? 'entregada' : 'pendiente'
}
