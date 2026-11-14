/**
 * Nombres de los roles, tal como están en la base (los devuelve GET /api/auth/me).
 *
 * Usar siempre estas constantes en vez de escribir el nombre a mano: el guard del
 * router y tieneRol() los comparan como texto, y un nombre mal escrito deja a
 * todos afuera de la pantalla sin ningún error.
 */
export const ROLES = Object.freeze({
  ADMIN: 'Admin',
  JEFE_SERVICIO: 'Jefe de Servicio',
  SERVICIO_ALIMENTACION: 'Servicio Alimentación',
  SECTOR_COMEDOR: 'Sector Comedor',
})

/**
 * Roles que pueden iniciar sesión en el portal (consigna: el Admin usa la app de administración).
 */
export const ROLES_PORTAL = Object.freeze([
  ROLES.JEFE_SERVICIO,
  ROLES.SERVICIO_ALIMENTACION,
  ROLES.SECTOR_COMEDOR,
])
