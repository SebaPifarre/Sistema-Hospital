/**
 * Estado de la sesión del portal.
 *
 * Es de uso interno de la sesión: lo usan el login, la barra superior, el guard
 * del router y el cliente HTTP. Los módulos no lo importan; para saber quién es
 * el usuario usan useUsuario().
 *
 * El token no se guarda acá: viaja en una cookie HttpOnly que JavaScript no puede
 * leer. Solo se guardan los datos del usuario y el token CSRF, que vienen de
 * GET /api/auth/me. Al recargar la página el store queda vacío, pero la cookie sigue
 * y cargarUsuario() los recupera.
 *
 * El token CSRF se guarda en memoria y no se lee de la cookie csrf_access_token
 * porque en producción la API está en otro dominio que el portal, y JavaScript no
 * puede leer las cookies de otro dominio. El cliente HTTP lo manda en el header
 * X-CSRF-TOKEN.
 */
import { defineStore } from 'pinia'
import cliente from '@/api/cliente'
import { desactivarSeleccionAutomatica } from '@/composables/useBotonGoogle'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    usuario: null, // { id, nombre, apellido, email, rol, sector_id, sector }
    csrfToken: null, // va en el header X-CSRF-TOKEN de los requests que modifican datos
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
     * después se piden los datos del usuario a /api/auth/me. Si el usuario no puede
     * usar el portal (bloqueado o rol Admin), la API responde 403 con el motivo y no
     * crea la sesión.
     *
     * @param {string} email - email ingresado.
     * @param {string} password - contraseña ingresada.
     * @returns {Promise<void>}
     * @throws {{status: number, detalle: string}} 400 si faltan datos, 401 si las
     *   credenciales no sirven, 403 si el usuario no puede usar el portal.
     */
    async login(email, password) {
      await cliente.post('/auth/login', { email, password }, { sinAviso: true }) // el error lo muestra el formulario
      await this.cargarUsuario()
    },

    /**
     * Inicia sesión con una cuenta de Google y carga los datos del usuario.
     *
     * Manda el ID token que devolvió Google a la API, que lo verifica, busca al
     * usuario por el email de la cuenta y crea la misma sesión que el login con
     * contraseña. El ID token se usa solo acá: no se guarda en el store.
     *
     * @param {string} idToken - el ID token de la cuenta elegida en la ventana de Google.
     * @returns {Promise<void>}
     * @throws {{status: number, detalle: string}} 401 si el token no es válido, 403 si
     *   la cuenta no corresponde a un usuario que pueda usar el portal, 503 si el login
     *   con Google no está disponible.
     */
    async loginConGoogle(idToken) {
      await cliente.post('/auth/google', { id_token: idToken }, { sinAviso: true }) // el error lo muestra el formulario
      await this.cargarUsuario()
    },

    /**
     * Pide los datos del usuario de la sesión actual y los guarda en el store, junto
     * con el token CSRF de la sesión.
     *
     * @returns {Promise<void>}
     * @throws {{status: number, detalle: string}} 401 si no hay sesión válida; status 0
     *   si la respuesta no trae un usuario.
     */
    async cargarUsuario() {
      const { data } = await cliente.get('/auth/me', { sinAviso: true }) // sin sesión, el guard lleva al login
      // si la respuesta no es un usuario (por ejemplo, el index.html cuando la URL de la API está mal
      // configurada), no hay sesión: sin este control usuario quedaba undefined y logueado en true
      if (!data?.data?.rol) {
        this.limpiar()
        throw { status: 0, detalle: 'No se pudo conectar con el servidor', campo: null }
      }
      this.usuario = data.data
      this.csrfToken = data.csrf_token ?? null
    },

    /**
     * Cierra la sesión: el servidor borra las cookies y se limpia el store.
     *
     * Si la sesión ya había vencido, el servidor responde 401, pero igual se
     * limpia del lado del cliente. Si se entró con Google, además se le pide que no
     * elija la cuenta sola la próxima vez (la sesión de Google del navegador sigue
     * abierta: cerrarla le corresponde a la persona).
     *
     * @returns {Promise<void>}
     */
    async logout() {
      try {
        await cliente.post('/auth/logout', null, { sinAviso: true }) // si falla, igual se cierra la sesión local
      } catch {
        // la sesión ya no era válida: no hay nada que cerrar en el servidor
      }
      desactivarSeleccionAutomatica()
      this.limpiar()
    },

    /**
     * Borra la sesión local sin llamar al servidor.
     *
     * La usa el cliente HTTP ante un 401, cuando la sesión ya no es válida.
     */
    limpiar() {
      this.usuario = null
      this.csrfToken = null
    },
  },
})
