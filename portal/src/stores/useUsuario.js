/**
 * Datos del usuario logueado, de solo lectura.
 *
 * Es lo único de la sesión que importan los módulos. Ocultar cosas según el rol
 * es solo para la interfaz: la seguridad real está en la API
 * (@requiere_permiso_api), que vuelve a verificar los permisos en cada request.
 */
import { computed } from 'vue'
import { useAuthStore } from './auth'

/**
 * Devuelve los datos del usuario logueado, para leer desde cualquier componente.
 *
 * Los valores son computed sin setter: se actualizan solos cuando cambia la
 * sesión y no se pueden modificar desde afuera.
 *
 * @example
 * import { useUsuario } from '@/stores/useUsuario'
 * import { ROLES } from '@/utils/roles'
 * const { nombre, sectorId, tieneRol } = useUsuario()
 * if (tieneRol(ROLES.SERVICIO_ALIMENTACION)) { ... }
 *
 * @returns {{
 *   logueado: import('vue').ComputedRef<boolean>,
 *   nombre: import('vue').ComputedRef<string|undefined>,
 *   apellido: import('vue').ComputedRef<string|undefined>,
 *   email: import('vue').ComputedRef<string|undefined>,
 *   rol: import('vue').ComputedRef<string|undefined>,
 *   sectorId: import('vue').ComputedRef<number|null|undefined>,
 *   sector: import('vue').ComputedRef<string|null|undefined>,
 *   tieneRol: (...roles: string[]) => boolean
 * }} los datos del usuario (undefined si no hay sesión) y tieneRol, que indica
 *   si el rol del usuario es alguno de los recibidos.
 */
export function useUsuario() {
  const auth = useAuthStore()

  return {
    logueado: computed(() => auth.logueado),
    nombre: computed(() => auth.usuario?.nombre),
    apellido: computed(() => auth.usuario?.apellido),
    email: computed(() => auth.usuario?.email),
    rol: computed(() => auth.usuario?.rol),
    sectorId: computed(() => auth.usuario?.sector_id),
    sector: computed(() => auth.usuario?.sector),
    tieneRol: (...roles) => roles.includes(auth.usuario?.rol),
  }
}
