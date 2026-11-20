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
 * Devuelve las comidas con los horarios recibidos de la configuración.
 * La API entrega `horarios_comidas` con `nombre`, `horario_inicio` y
 * `horario_fin`; el resto de la aplicación usa `id`, `desde` y `hasta`.
 * Si la configuración todavía no cargó, conserva los horarios por defecto.
 *
 * @param {{ valores?: { horarios_comidas?: Array } } | null} configuracion
 * @returns {Array} comidas en el formato que usan los componentes del portal.
 */
export function obtenerComidas(configuracion) {
  const horarios = configuracion?.valores?.horarios_comidas
  if (!Array.isArray(horarios) || horarios.length === 0) return COMIDAS

  const normalizar = (texto) =>
    String(texto ?? '')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .toLowerCase()
      .trim()

  return COMIDAS.map((comida) => {
    const horario = horarios.find((item) => normalizar(item.nombre) === normalizar(comida.nombre))
    if (!horario) return comida

    return {
      ...comida,
      desde: horario.horario_inicio ?? horario.desde ?? comida.desde,
      hasta: horario.horario_fin ?? horario.hasta ?? comida.hasta,
    }
  })
}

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
