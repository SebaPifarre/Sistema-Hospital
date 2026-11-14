/**
 * Estado de la sesión del portal.
 *
 * Es de uso interno de la sesión: lo usan el login, la barra superior, el guard
 * del router y el cliente HTTP. Los módulos no lo importan; para saber quién es
 * el usuario usan useUsuario().
 *
 * El token no se guarda acá: viaja en una cookie HttpOnly que JavaScript no puede
 * leer. Solo se guardan los datos del usuario, que vienen de GET /api/auth/me. Al
 * recargar la página el store queda vacío, pero la cookie sigue y cargarUsuario()
 * los recupera.
 */
import { defineStore } from 'pinia'
import cliente from '@/api/cliente'
import { ROLES_PORTAL } from '@/utils/roles'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    usuario: null, // { id, nombre, apellido, email, rol, sector_id, sector }
  }),

  getters: {
    /**
     * Indica si hay un usuario con sesión iniciada.
     *
     * @param {object} state - el estado del store.
     * @returns {boolean} true si ya se cargaron los datos del usuario.
     */
    logueado: (state) => state.usuario !== null,
  },

  actions: {
    /**
     * Inicia sesión con email y contraseña y carga los datos del usuario.
     *
     * El servidor responde con las cookies de la sesión (el JWT y la del CSRF);
     * después se piden los datos del usuario a /api/auth/me. Solo pueden entrar al
     * portal los roles de ROLES_PORTAL: con cualquier otro (el Admin) se cierra la
     * sesión recién creada.
     *
     * @param {string} email - email ingresado.
     * @param {string} password - contraseña ingresada.
     * @returns {Promise<void>}
     * @throws {{status: number, detalle: string}} 400 si faltan datos, 401 si las
     *   credenciales no sirven, 403 si el rol no puede usar el portal.
     */
    async login(email, password) {
      await cliente.post('/auth/login', { email, password }, { sinAviso: true }) // el error lo muestra el formulario
      await this.cargarUsuario()
      if (!ROLES_PORTAL.includes(this.usuario.rol)) {
        await this.logout()
        throw { status: 403, detalle: 'Tu usuario no tiene acceso al portal. Usá la aplicación de administración.' }
      }
    },

    /**
     * Pide los datos del usuario de la sesión actual y los guarda en el store.
     *
     * @returns {Promise<void>}
     * @throws {{status: number, detalle: string}} 401 si no hay sesión válida.
     */
    async cargarUsuario() {
      const { data } = await cliente.get('/auth/me', { sinAviso: true }) // sin sesión, el guard lleva al login
      this.usuario = data.data
    },

    /**
     * Cierra la sesión: el servidor borra las cookies y se limpia el store.
     *
     * Si la sesión ya había vencido, el servidor responde 401, pero igual se
     * limpia del lado del cliente.
     *
     * @returns {Promise<void>}
     */
    async logout() {
      try {
        await cliente.post('/auth/logout', null, { sinAviso: true }) // si falla, igual se cierra la sesión local
      } catch {
        // la sesión ya no era válida: no hay nada que cerrar en el servidor
      }
      this.limpiar()
    },

    /**
     * Borra la sesión local sin llamar al servidor.
     *
     * La usa el cliente HTTP ante un 401, cuando la sesión ya no es válida.
     */
    limpiar() {
      this.usuario = null
    },
  },
})
