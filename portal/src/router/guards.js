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
import { START_LOCATION } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useConfiguracionStore } from '@/stores/configuracion'

/**
 * Indica si la navegación no la pidió el usuario actual: llega con las flechas del
 * navegador o es la redirección que hace el login.
 *
 * El historial del navegador guarda las pantallas de antes del login, que pueden ser
 * de otro usuario con otro rol (y la ruta "volver" del login también). Volver a ellas
 * no es un intento de entrar a algo prohibido, así que no corresponde "acceso denegado".
 *
 * Con las flechas, el navegador ya cambió de entrada cuando corre el guard: el estado
 * que guarda vue-router en history.state es el del destino. En una navegación normal
 * todavía es el de la pantalla actual. Si la entrada es de otra carga de la página
 * (por ejemplo, de antes de un F5), el navegador la vuelve a cargar entera: en esa
 * primera navegación se mira cómo se abrió la página. Escribir la URL o recargar no
 * cuenta.
 *
 * @param {import('vue-router').RouteLocationNormalized} destino - la ruta a la que se va.
 * @param {import('vue-router').RouteLocationNormalized} origen - la ruta de la que se viene.
 * @returns {boolean} true si viene del historial o del login.
 */
function navegacionHeredada(destino, origen) {
  if (origen === START_LOCATION) {
    return performance.getEntriesByType('navigation')[0]?.type === 'back_forward'
  }
  return origen.name === 'login' || window.history.state?.current === destino.fullPath
}

/**
 * Registra el guard en el router.
 *
 * Antes de cada navegación: si la ruta no es pública y el store está vacío (recién
 * se abrió o se recargó la página), pide los datos del usuario a la API con la
 * cookie de la sesión. Sin sesión válida manda al login, guardando la ruta pedida
 * para volver después; si el rol no tiene acceso manda a "acceso denegado", salvo
 * que la ruta venga del historial o del login (ver navegacionHeredada): ahí va al
 * inicio del rol. Un usuario con sesión que entra al login va al inicio.
 *
 * @param {import('vue-router').Router} router - el router de la aplicación.
 */
export function protegerRutas(router) {
  router.beforeEach(async (destino, origen) => {
    const auth = useAuthStore()
    const configuracion = useConfiguracionStore()

    // Consultar el modo mantenimiento antes de solicitar una sesión.
    if (destino.name !== 'mantenimiento') {
      try {
        await configuracion.cargar({ actualizar: true })
        if (configuracion.valores?.mantenimiento_activo) {
          return {
            name: 'mantenimiento',
            query: { mensaje: configuracion.valores.mensaje_mantenimiento },
          }
        }
      } catch {
        // Si no se obtiene la configuración, continúa el flujo normal de sesión.
      }
    }

    if (!auth.logueado && !destino.meta.publica) {
      try {
        await auth.cargarUsuario()
      } catch {
        return { name: 'login', query: { volver: destino.fullPath } }
      }
    }

    if (destino.meta.publica) {
      return auth.logueado && destino.name === 'login' ? { name: 'inicio' } : true
    }

    // un "acceso denegado" viejo del historial no le dice nada al usuario actual
    if (destino.name === 'acceso-denegado' && navegacionHeredada(destino, origen)) {
      return { name: 'inicio' }
    }

    const roles = destino.meta.roles
    if (roles && !roles.includes(auth.usuario.rol)) {
      return navegacionHeredada(destino, origen) ? { name: 'inicio' } : { name: 'acceso-denegado' }
    }
    return true
  })
}
