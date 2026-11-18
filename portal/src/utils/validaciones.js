/**
 * Reglas de validación de los formularios del portal.
 *
 * Todas las validaciones del cliente salen de acá: las vistas no escriben regex ni
 * chequeos propios. Si hace falta una regla nueva, se agrega en este archivo. Los
 * límites son los mismos que usa la API (core/validaciones del admin), para que el
 * cliente no deje pasar algo que el servidor después rechace, ni al revés.
 *
 * Cada regla es una fábrica: se llama con el mensaje (opcional) y devuelve una
 * función (valor, valores) => mensaje | null, donde valores son todos los campos
 * del formulario (para reglas que dependen de otro campo).
 *
 * Las reglas de formato no se quejan de un campo vacío: eso lo dice requerido().
 * Así un campo opcional puede tener formato sin volverse obligatorio.
 *
 * Se usan con useFormulario (@/composables/useFormulario):
 *   { dni: [requerido('Ingresá el DNI'), dni()] }
 */

const FORMATO_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
const FORMATO_DNI = /^\d{7,8}$/
const FORMATO_NOMBRE = /^[\p{L}\s'-]+$/u // letras (con tildes y ñ), espacios, apóstrofo y guion
const FORMATO_FECHA = /^(\d{4})-(\d{2})-(\d{2})$/ // el que usan <input type="date"> y la API

/**
 * Indica si un valor cuenta como vacío (null, undefined o texto en blanco).
 *
 * @param {*} valor - valor del campo.
 * @returns {boolean} true si no se cargó nada.
 */
function vacio(valor) {
  return valor === null || valor === undefined || String(valor).trim() === ''
}

/**
 * Convierte una fecha AAAA-MM-DD en un Date local, o null si no es una fecha real.
 *
 * Se arma con año, mes y día (no con new Date(texto)) para que no la corra la zona
 * horaria, y se compara de vuelta para rechazar fechas como 2026-02-31.
 *
 * @param {string} texto - fecha en formato AAAA-MM-DD.
 * @returns {Date|null} la fecha a las 00:00 locales, o null.
 */
function leerFecha(texto) {
  const partes = FORMATO_FECHA.exec(String(texto).trim())
  if (!partes) return null
  const [anio, mes, dia] = partes.slice(1).map(Number)
  const fecha = new Date(anio, mes - 1, dia)
  return fecha.getFullYear() === anio && fecha.getMonth() === mes - 1 && fecha.getDate() === dia
    ? fecha
    : null
}

/**
 * Aplica las reglas de un campo en orden y devuelve el primer error.
 *
 * @param {*} valor - valor del campo.
 * @param {Function[]} reglas - reglas del campo.
 * @param {object} valores - todos los valores del formulario.
 * @returns {string|null} el mensaje de error, o null si el valor es válido.
 */
export function validarCampo(valor, reglas, valores) {
  for (const regla of reglas) {
    const mensaje = regla(valor, valores)
    if (mensaje) return mensaje
  }
  return null
}

/**
 * El campo tiene que tener un valor.
 *
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const requerido =
  (mensaje = 'Este campo es obligatorio') =>
  (valor) =>
    vacio(valor) ? mensaje : null

/**
 * El campo es obligatorio solo cuando se cumple una condición sobre el formulario.
 *
 * @example
 * sector_id: [requeridoSi((v) => v.id_tipo_personal === ID_FIJO, 'Elegí un sector')]
 *
 * @param {(valores: object) => boolean} condicion - recibe todos los valores.
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const requeridoSi =
  (condicion, mensaje = 'Este campo es obligatorio') =>
  (valor, valores) =>
    condicion(valores) && vacio(valor) ? mensaje : null

/**
 * Formato de correo electrónico.
 *
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const email =
  (mensaje = 'El email no tiene un formato válido') =>
  (valor) =>
    vacio(valor) || FORMATO_EMAIL.test(String(valor).trim()) ? null : mensaje

/**
 * DNI: solo números, 7 u 8 dígitos (igual que validar_datos_basicos en la API).
 *
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const dni =
  (mensaje = 'El DNI debe tener 7 u 8 dígitos, sin puntos') =>
  (valor) =>
    vacio(valor) || FORMATO_DNI.test(String(valor).trim()) ? null : mensaje

/**
 * Nombre o apellido: letras, espacios, apóstrofo y guion.
 *
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const nombre =
  (mensaje = 'Solo puede tener letras, espacios, apóstrofos y guiones') =>
  (valor) =>
    vacio(valor) || FORMATO_NOMBRE.test(String(valor).trim()) ? null : mensaje

/**
 * Cantidad de caracteres (sin contar los espacios de los extremos) entre min y max.
 *
 * @param {number} min - mínimo de caracteres.
 * @param {number} max - máximo de caracteres.
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const longitud =
  (min, max, mensaje = `Debe tener entre ${min} y ${max} caracteres`) =>
  (valor) => {
    if (vacio(valor)) return null
    const largo = String(valor).trim().length
    return largo < min || largo > max ? mensaje : null
  }

/**
 * Número entero entre min y max, inclusive.
 *
 * @param {number} min - valor mínimo.
 * @param {number} max - valor máximo.
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const enteroEntre =
  (min, max, mensaje = `Debe ser un número entero entre ${min} y ${max}`) =>
  (valor) => {
    if (vacio(valor)) return null
    const numero = Number(valor)
    return Number.isInteger(numero) && numero >= min && numero <= max ? null : mensaje
  }

/**
 * Número entero mayor que cero (cantidades y cupos).
 *
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const mayorQueCero =
  (mensaje = 'Debe ser un número entero mayor que cero') =>
  (valor) => {
    if (vacio(valor)) return null
    const numero = Number(valor)
    return Number.isInteger(numero) && numero > 0 ? null : mensaje
  }

/**
 * Fecha válida en formato AAAA-MM-DD (el valor de un <input type="date">).
 *
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const fecha =
  (mensaje = 'La fecha no es válida') =>
  (valor) =>
    vacio(valor) || leerFecha(valor) ? null : mensaje

/**
 * La fecha no puede ser anterior a hoy. Si la fecha no es válida no dice nada: eso
 * lo informa fecha().
 *
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const noPasada =
  (mensaje = 'La fecha no puede ser anterior a hoy') =>
  (valor) => {
    const elegida = vacio(valor) ? null : leerFecha(valor)
    if (!elegida) return null
    const hoy = new Date()
    hoy.setHours(0, 0, 0, 0)
    return elegida < hoy ? mensaje : null
  }

/**
 * La fecha no puede ser anterior a la de otro campo (el "hasta" de un rango).
 *
 * @example
 * hasta: [requerido(), fecha(), noAnteriorA('desde', 'La fecha final no puede ser anterior a la inicial')]
 *
 * @param {string} otroCampo - nombre del campo con la fecha inicial.
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const noAnteriorA =
  (otroCampo, mensaje = 'La fecha final no puede ser anterior a la inicial') =>
  (valor, valores) => {
    const fin = vacio(valor) ? null : leerFecha(valor)
    const inicio = vacio(valores[otroCampo]) ? null : leerFecha(valores[otroCampo])
    return fin && inicio && fin < inicio ? mensaje : null
  }

/**
 * El valor tiene que ser igual al de otro campo (confirmación de contraseña).
 *
 * @param {string} otroCampo - nombre del campo a comparar.
 * @param {string} [mensaje] - mensaje de error.
 * @returns {Function} la regla.
 */
export const coincideCon =
  (otroCampo, mensaje = 'Los valores no coinciden') =>
  (valor, valores) =>
    vacio(valor) || valor === valores[otroCampo] ? null : mensaje
