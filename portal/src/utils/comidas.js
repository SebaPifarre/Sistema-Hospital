/**
 * Las cuatro comidas del día con su horario de servicio.
 *
 * Los horarios los fija el Servicio de Alimentación. Mientras la API no los
 * entregue, el portal usa estos, que son los de la maqueta v3.
 * "icono" es un nombre de componentes/IconoLinea.vue.
 */
export const COMIDAS = Object.freeze([
  { id: 'desayuno', nombre: 'Desayuno', icono: 'desayuno', desde: '07:00', hasta: '09:30' },
  { id: 'almuerzo', nombre: 'Almuerzo', icono: 'almuerzo', desde: '12:00', hasta: '14:30' },
  { id: 'merienda', nombre: 'Merienda', icono: 'merienda', desde: '16:00', hasta: '17:30' },
  { id: 'cena', nombre: 'Cena', icono: 'luna', desde: '20:00', hasta: '22:00' },
])

/**
 * Pasa una hora "HH:MM" a minutos desde la medianoche.
 *
 * @param {string} hora - hora en formato 24 h, por ejemplo "12:30".
 * @returns {number} minutos desde las 00:00 (750 para "12:30").
 */
export function aMinutos(hora) {
  const [h, m] = hora.split(':').map(Number)
  return h * 60 + m
}

/**
 * Nombre de una comida en singular o plural según la cantidad ("almuerzo" / "almuerzos").
 *
 * @param {string} nombre - nombre de la comida ("Almuerzo").
 * @param {number} cantidad - cuántas.
 * @returns {string} el nombre en minúscula, con "s" si la cantidad no es 1.
 */
export function comidaConCantidad(nombre, cantidad) {
  const base = nombre.toLowerCase()
  return cantidad === 1 ? base : `${base}s`
}
