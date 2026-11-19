/**
 * Formatos de texto del portal: cómo se muestran los datos de una persona.
 *
 * Son solo para mostrar: a la API siempre se manda el DNI sin puntos y solo con dígitos.
 * La guía de estilos (docs/GUIA-CSS.md, sección 4) pide el DNI con puntos en todas las pantallas.
 */

/**
 * Pasa un DNI a su forma con puntos (40111222 → 40.111.222).
 *
 * @param {string|number} dni - el DNI, solo con dígitos.
 * @returns {string} el DNI con puntos de mil.
 */
export function formatoDni(dni) {
  return String(dni ?? '').replace(/\B(?=(\d{3})+(?!\d))/g, '.')
}

/**
 * Iniciales de una persona, para el avatar.
 *
 * @param {{nombre: string, apellido: string}} persona - la persona.
 * @returns {string} dos letras en mayúscula (nombre y apellido).
 */
export function iniciales(persona) {
  return `${persona.nombre?.[0] ?? ''}${persona.apellido?.[0] ?? ''}`.toUpperCase()
}

/**
 * Pasa un texto a minúsculas y sin tildes, para comparar nombres sin que importen
 * las mayúsculas ni los acentos ("Celíaco" y "celiaco" quedan iguales).
 *
 * @param {string} texto - texto a normalizar.
 * @returns {string} el texto normalizado.
 */
export function normalizarTexto(texto) {
  return texto
    .normalize('NFD')
    .replace(/\p{Diacritic}/gu, '')
    .toLowerCase()
}
