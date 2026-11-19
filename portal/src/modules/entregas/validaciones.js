import { validarCampo, requerido, dni, nombre } from '@/utils/validaciones'

/**
 * Máximo de personas en una misma entrega, por defecto. El valor real lo configura el servidor
 * (MAX_PERSONAS_POR_ENTREGA) y el kiosco lo pide con GET /deliveries/config (ver useKiosco); este
 * se usa mientras no llega o si falla. Quien lo hace cumplir es siempre el servidor.
 */
export const MAX_PERSONAS = 20

/** Cantidad máxima de dígitos de un DNI (el teclado no deja escribir más). */
export const DNI_MAXIMO = 8

/**
 * Valida el DNI que se está escribiendo en el teclado numérico.
 *
 * @param {string} texto - dígitos ingresados hasta el momento.
 * @returns {string|null} el mensaje de error, o null si el DNI es válido.
 */
export function validarDni(texto) {
  return validarCampo(texto, [dni('El DNI tiene 7 u 8 dígitos')], {})
}

/**
 * Valida los datos de quien retira cuando no es una de las personas del retiro.
 *
 * @param {{dni: string, nombre: string, apellido: string}} datos - lo que se cargó.
 * @returns {Record<string, string>} los errores por campo; vacío si está todo bien.
 */
export function validarTercero(datos) {
  const errores = {
    dni: validarCampo(
      datos.dni,
      [requerido('Ingresá el DNI'), dni('El DNI tiene 7 u 8 dígitos')],
      {},
    ),
    nombre: validarCampo(datos.nombre, [requerido('Ingresá el nombre'), nombre()], {}),
    apellido: validarCampo(datos.apellido, [requerido('Ingresá el apellido'), nombre()], {}),
  }
  return Object.fromEntries(Object.entries(errores).filter(([, mensaje]) => mensaje))
}
