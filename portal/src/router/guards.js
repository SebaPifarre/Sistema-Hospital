/**
 * Guard de navegación: controla la sesión y el rol antes de mostrar cada pantalla.
 *
 * Las rutas declaran en meta:
 * - publica: true      → se puede entrar sin sesión (el login).
 * - roles: [...]       → solo esos roles pueden entrar. Sin roles, alcanza con tener sesión.
 *
 * Es solo para la interfaz: la seguridad real la da la API, que verifica la sesión
 * y los permisos en cada request.
 */
import { useAuthStore } from '@/stores/auth'

/**
 * Registra el guard en el router.
 *
 * Antes de cada navegación: si la ruta no es pública y el store está vacío (recién
 * se abrió o se recargó la página), pide los datos del usuario a la API con la
 * cookie de la sesión. Sin sesión válida manda al login, guardando la ruta pedida
 * para volver después; si el rol no tiene acceso manda a "acceso denegado". Un
 * usuario con sesión que entra al login va al inicio.
 *
 * @param {import('vue-router').Router} router - el router de la aplicación.
 */
export function protegerRutas(router) {
  router.beforeEach(async (destino) => {
    const auth = useAuthStore()

    if (!auth.logueado && !destino.meta.publica) {
      try {
        await auth.cargarUsuario()
      } catch(error) {
        if (error?.codigo === 'maintenance_mode') {
          return {
            name: 'mantenimiento',
            query: { mensaje: error.detalle },
          }
        }
        return { name: 'login', query: { volver: destino.fullPath } }
      }
    }

    if (destino.meta.publica) {
      return auth.logueado && destino.name === 'login' ? { name: 'inicio' } : true
    }

    const roles = destino.meta.roles
    if (roles && !roles.includes(auth.usuario.rol)) {
      return { name: 'acceso-denegado' }
    }
    return true
  })
}
