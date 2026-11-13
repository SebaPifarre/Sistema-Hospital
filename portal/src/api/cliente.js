/**
 * Cliente HTTP único del portal: todas las llamadas a la API pasan por acá.
 *
 * La URL base sale de la variable de entorno VITE_API_URL ("/api": en desarrollo
 * la reenvía el proxy de Vite y en producción nginx). La sesión viaja en una
 * cookie HttpOnly que el navegador manda solo; JavaScript no puede leer el token,
 * solo la cookie csrf_access_token, cuyo valor se manda en el header X-CSRF-TOKEN
 * en los métodos que modifican datos. Los errores se devuelven siempre con la
 * forma { status, detalle }, y ante un 401 se cierra la sesión local y se va al login.
 *
 * Los módulos lo usan desde su servicio.js:
 *   import cliente from '@/api/cliente'
 */
import axios from 'axios'
import router from '@/router'
import { useAuthStore } from '@/stores/auth'

const METODOS_CON_CSRF = ['post', 'put', 'patch', 'delete']

// un 401 en estas rutas no redirige: en el login son credenciales incorrectas (las muestra
// el formulario) y /auth/me lo llama el guard del router, que ya decide a dónde ir
const RUTAS_SIN_REDIRECCION = ['/auth/login', '/auth/me']

const cliente = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  withCredentials: true, // que viajen las cookies aunque la API esté en otro origen
})

/**
 * Lee el valor de una cookie que no sea HttpOnly.
 *
 * @param {string} nombre - nombre de la cookie.
 * @returns {string|null} el valor decodificado, o null si la cookie no existe.
 */
function leerCookie(nombre) {
  const fila = document.cookie.split('; ').find((c) => c.startsWith(`${nombre}=`))
  return fila ? decodeURIComponent(fila.split('=')[1]) : null
}

/**
 * Agrega el header X-CSRF-TOKEN a los requests que modifican datos.
 *
 * Cuando el token viaja en la cookie, la API exige en POST, PUT, PATCH y DELETE
 * el mismo valor que la cookie csrf_access_token. Un sitio externo puede hacer que
 * el navegador mande la cookie, pero no puede leerla para armar este header.
 *
 * @param {import('axios').InternalAxiosRequestConfig} config - el request que está por salir.
 * @returns {import('axios').InternalAxiosRequestConfig} el mismo request, con el header si corresponde.
 */
function agregarCsrf(config) {
  if (METODOS_CON_CSRF.includes(config.method)) {
    const csrf = leerCookie('csrf_access_token')
    if (csrf) config.headers['X-CSRF-TOKEN'] = csrf
  }
  return config
}

/**
 * Convierte cualquier error de un request al formato único { status, detalle }.
 *
 * El detalle sale del cuerpo de la respuesta (formato de la API: { error, detalle };
 * algunos endpoints todavía responden { error: "mensaje" }). Si no hubo respuesta
 * del servidor, el status es 0. Ante un 401 limpia la sesión local y redirige al
 * login guardando la ruta actual para volver después, salvo en las rutas de
 * RUTAS_SIN_REDIRECCION.
 *
 * @param {import('axios').AxiosError} error - el error que devolvió axios.
 * @returns {Promise<never>} siempre rechazada.
 * @throws {{status: number, detalle: string}} el error con el formato único.
 */
function manejarError(error) {
  const status = error.response?.status ?? 0
  const cuerpo = error.response?.data
  const detalle =
    cuerpo?.detalle ??
    (typeof cuerpo?.error === 'string' ? cuerpo.error : null) ??
    (status === 0 ? 'No se pudo conectar con el servidor' : 'Ocurrió un error inesperado')

  if (status === 401) {
    useAuthStore().limpiar()
    const redirigir = !RUTAS_SIN_REDIRECCION.includes(error.config?.url)
    const actual = router.currentRoute.value
    if (redirigir && actual.name !== 'login') {
      router.push({ name: 'login', query: { volver: actual.fullPath } })
    }
  }

  return Promise.reject({ status, detalle })
}

cliente.interceptors.request.use(agregarCsrf)
cliente.interceptors.response.use((respuesta) => respuesta, manejarError)

export default cliente
