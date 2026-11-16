/**
 * Secciones de la barra de navegación según el rol (maqueta v3, página 4: "Mapa por rol").
 *
 * Cada sección apunta a una ruta por su nombre. El layout muestra solo las secciones
 * cuya ruta existe: cuando un módulo registra su ruta con ese nombre, la pestaña
 * aparece sola. La primera sección de cada rol es su pantalla de inicio.
 *
 * Los permisos de cada ruta se declaran igual en su meta.roles: la barra solo ordena
 * la navegación, no protege nada.
 */
import { ROLES } from '@/utils/roles'

/**
 * @typedef {object} Seccion
 * @property {string} ruta - nombre de la ruta (el "name" en rutas.js del módulo).
 * @property {string} titulo - texto de la pestaña.
 * @property {string} icono - nombre del ícono en componentes/IconoLinea.vue.
 */

/** @type {Record<string, Seccion[]>} */
export const SECCIONES = {
  [ROLES.JEFE_SERVICIO]: [
    { ruta: 'pedidos', titulo: 'Pedidos', icono: 'pedidos' },
    { ruta: 'personal', titulo: 'Personal', icono: 'personal' },
    { ruta: 'cupos', titulo: 'Cupos', icono: 'cupos' },
  ],
  [ROLES.SERVICIO_ALIMENTACION]: [
    { ruta: 'autorizaciones', titulo: 'Pedidos', icono: 'autorizaciones' },
    { ruta: 'cupos-sectores', titulo: 'Cupos', icono: 'cupos' },
    { ruta: 'residentes', titulo: 'Residentes', icono: 'residentes' },
    { ruta: 'reportes', titulo: 'Reportes', icono: 'reportes' },
  ],
  [ROLES.SECTOR_COMEDOR]: [{ ruta: 'kiosco', titulo: 'Kiosco', icono: 'kiosco' }],
}

/**
 * Devuelve las secciones del rol que ya tienen su ruta registrada.
 *
 * @param {string|undefined} rol - rol del usuario logueado.
 * @param {import('vue-router').Router} router - el router, para saber qué rutas existen.
 * @returns {Seccion[]} las secciones a mostrar, en orden.
 */
export function seccionesDelRol(rol, router) {
  return (SECCIONES[rol] ?? []).filter((s) => router.hasRoute(s.ruta))
}
