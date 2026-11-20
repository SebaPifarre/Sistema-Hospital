import { COMIDAS, aMinutos } from '@/utils/comidas'
import { horaLocal } from '@/utils/fechas'

/**
 * Comida que corresponde servir a una hora, según los horarios de utils/comidas.
 *
 * Dentro del horario de una comida es esa. Entre dos comidas, la que sigue; pasada la
 * última, la última. El usuario del kiosco puede cambiarla a mano.
 *
 * @param {Date} [ahora] - momento a evaluar (por defecto, ahora). Se usa su hora en Buenos Aires.
 * @param {Array} [comidas] - comidas con sus horarios (por defecto, las de utils/comidas; el kiosco pasa
 *   las que configuró el Servicio de Alimentación).
 * @returns {string} el id de la comida ('desayuno', 'almuerzo', 'merienda' o 'cena').
 */
export function comidaEnCurso(ahora = new Date(), comidas = COMIDAS) {
  // la hora del hospital, no la del dispositivo
  const minutos = aMinutos(horaLocal(ahora.toISOString()))
  const actual = comidas.find((c) => minutos >= aMinutos(c.desde) && minutos <= aMinutos(c.hasta))
  if (actual) return actual.id
  const siguiente = comidas.find((c) => aMinutos(c.desde) > minutos)
  return (siguiente ?? comidas[comidas.length - 1]).id
}
