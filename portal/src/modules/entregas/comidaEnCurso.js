import { COMIDAS, aMinutos } from '@/utils/comidas'

/**
 * Comida que corresponde servir a una hora, según los horarios de utils/comidas.
 *
 * Dentro del horario de una comida es esa. Entre dos comidas, la que sigue; pasada la
 * última, la última. El usuario del kiosco puede cambiarla a mano.
 *
 * @param {Date} [ahora] - momento a evaluar (por defecto, ahora).
 * @returns {string} el id de la comida ('desayuno', 'almuerzo', 'merienda' o 'cena').
 */
export function comidaEnCurso(ahora = new Date()) {
  const minutos = ahora.getHours() * 60 + ahora.getMinutes()
  const actual = COMIDAS.find((c) => minutos >= aMinutos(c.desde) && minutos <= aMinutos(c.hasta))
  if (actual) return actual.id
  const siguiente = COMIDAS.find((c) => aMinutos(c.desde) > minutos)
  return (siguiente ?? COMIDAS[COMIDAS.length - 1]).id
}
