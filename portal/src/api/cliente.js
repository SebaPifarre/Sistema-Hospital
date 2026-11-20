/**
 * Cliente HTTP único del portal: todas las llamadas a la API pasan por acá.
 *
 * La URL base sale de la variable de entorno VITE_API_URL: en desarrollo "/api", que
 * la reenvía el proxy de Vite; en producción la URL completa de la API, que está en
 * otro dominio (Flask responde con CORS). La sesión viaja en una cookie HttpOnly que
 * el navegador manda solo; JavaScript no puede leer el token. El token CSRF de la
 * sesión lo devuelve /api/auth/me, se guarda en el store de auth y se manda en el
 * header X-CSRF-TOKEN en los métodos que modifican datos.
 *
 * El cliente maneja todos los errores antes que las vistas: los muestra en un aviso
 * flotante (con "Reintentar" en errores de red y del servidor) y los entrega con la
 * forma { status, detalle, campo, codigo, errores }. Ante un 401 cierra la sesión local y va al login.
 * Las vistas no tienen que mostrar nada; solo recargar sus datos ante un 409.
 *
 * La excepción es el 400 que la API informa con "campo" (el dato que no pasó la
 * validación): no muestra aviso, porque lo muestra el formulario junto a ese campo
 * (lo hace useFormulario, en @/composables/useFormulario).
 *
 * Los módulos lo usan desde su servicio.js:
 *   import cliente from '@/api/cliente'
 *
 * Para que un request no muestre aviso (porque la pantalla ya muestra el error):
 *   cliente.post('/auth/login', datos, { sinAviso: true })
 */
import axios from 'axios'
import router from '@/router'
import { useAuthStore } from '@/stores/auth'
import { useAvisosStore } from '@/stores/avisos'

const METODOS_CON_CSRF = ['post', 'put', 'patch', 'delete']

// un 401 en estas rutas no redirige: en los logins son credenciales o un ID token de Google
// inválidos (los muestra el formulario) y /auth/me lo llama el guard del router, que ya decide a dónde ir
const RUTAS_SIN_REDIRECCION = ['/auth/login', '/auth/google', '/auth/me']

const cliente = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  withCredentials: true, // que viajen las cookies aunque la API esté en otro origen
})

/**
 * Agrega el header X-CSRF-TOKEN a los requests que modifican datos.
 *
 * Cuando el token viaja en la cookie, la API exige en POST, PUT, PATCH y DELETE
 * el token CSRF de la sesión. Un sitio externo puede hacer que el navegador mande
 * la cookie, pero no puede conocer este valor para armar el header. No se lee de la
 * cookie csrf_access_token porque en producción esa cookie es del dominio de la API
 * y desde el portal no se puede leer: se toma del store, que lo recibe de /auth/me.
 *
 * @param {import('axios').InternalAxiosRequestConfig} config - el request que está por salir.
 * @returns {import('axios').InternalAxiosRequestConfig} el mismo request, con el header si corresponde.
 */
function agregarCsrf(config) {
  if (METODOS_CON_CSRF.includes(config.method)) {
    const csrf = useAuthStore().csrfToken
    if (csrf) config.headers['X-CSRF-TOKEN'] = csrf
  }
  return config
}

/**
 * Arma el mensaje para el usuario según el código de la respuesta.
 *
 * Errores del servidor (5xx) y sin conexión: un mensaje fijo, porque el detalle de
 * un 500 puede tener información interna del servidor. El resto: el detalle que
 * manda la API (formato oficial { error, detalle }; algunos endpoints todavía
 * responden { error: "mensaje" }).
 *
 * @param {number} status - código HTTP, o 0 si no hubo respuesta.
 * @param {object|undefined} cuerpo - cuerpo de la respuesta de error.
 * @returns {string} el mensaje.
 */
function mensajeDeError(status, cuerpo) {
  if (status === 0) return 'No se pudo conectar con el servidor'
  if (status >= 500) return 'Ocurrió un error en el servidor'
  return (
    cuerpo?.detalle ??
    (typeof cuerpo?.error === 'string' ? cuerpo.error : null) ??
    'Ocurrió un error inesperado'
  )
}

/**
 * Maneja cualquier error de un request antes de que llegue a la vista.
 *
 * - 401: limpia la sesión local y lleva al login (guardando la ruta para volver),
 *   salvo en RUTAS_SIN_REDIRECCION. No muestra aviso: el login explica lo que pasó.
 * - Sin conexión o error del servidor (0 o 5xx): muestra un aviso con "Reintentar" y
 *   espera. Si el usuario reintenta, repite el mismo request y la vista recibe su
 *   resultado; si cierra el aviso, la vista recibe el error.
 * - 400 con "campo": no muestra aviso; el formulario lo muestra junto al campo.
 * - Cualquier otro (400, 403, 404, 409...): muestra un aviso con el detalle.
 *
 * Los requests con la opción { sinAviso: true } no muestran aviso.
 *
 * @param {import('axios').AxiosError} error - el error que devolvió axios.
 * @returns {Promise<import('axios').AxiosResponse>} la respuesta, si se reintentó y salió bien.
 * @throws {{status: number, detalle: string, campo: string|null, codigo: string|undefined,
 *   errores: string[]|null, erroresPorPersona: {person_id: number, mensaje: string}[]|null}} el error
 *   con el formato único; campo es el dato inválido que
 *   informó la API en un 400, o null; codigo es el "error" de la respuesta (por ejemplo
 *   'maintenance_mode'); errores es la lista de mensajes cuando la API informa varios
 *   (las entregas: una línea por persona y comida), o null.
 */
async function manejarError(error) {
  const status = error.response?.status ?? 0
  const codigo = error.response?.data?.error
  const detalle = codigo === 'maintenance_mode'
    ? (error.response?.data?.mensaje ?? 'El sistema está en mantenimiento')
    : mensajeDeError(status, error.response?.data)
  const campo = status === 400 ? (error.response?.data?.campo ?? null) : null
  // errores: la lista de mensajes (una por persona y comida) que informan las entregas, o null
  const errores = Array.isArray(error.response?.data?.errores) ? error.response.data.errores : null
  // erroresPorPersona: [{ person_id, mensaje }] cuando la API sabe a qué persona corresponde cada error
  // (las entregas), para que la pantalla lo marque en su ficha; o null
  const erroresPorPersona = Array.isArray(error.response?.data?.errores_por_persona)
    ? error.response.data.errores_por_persona
    : null
  const conflictos = Array.isArray(error.response?.data?.conflictos)
    ? error.response.data.conflictos
    : null
  const errorDelPortal = { status, detalle, campo, codigo, errores, erroresPorPersona, conflictos }

  if (status === 503 && codigo === 'maintenance_mode') {
    // Cuando /auth/me falla dentro del guard, el guard decide la ruta de destino.
    // Durante el login, en cambio, el interceptor debe llevar directamente a mantenimiento.
    const consultaSesionEnGuard =
      error.config?.url === '/auth/me' && router.currentRoute.value.name !== 'login'

    if (!consultaSesionEnGuard && router.currentRoute.value.name !== 'mantenimiento') {
      await router.replace({
        name: 'mantenimiento',
        query: { mensaje: detalle },
      })
    }
    throw errorDelPortal
  }

  if (status === 401) {
    useAuthStore().limpiar()
    const redirigir = !RUTAS_SIN_REDIRECCION.includes(error.config?.url)
    const actual = router.currentRoute.value
    if (redirigir && actual.name !== 'login') {
      router.push({ name: 'login', query: { volver: actual.fullPath } })
    }
    throw errorDelPortal
  }

  // El componente mostrará localmente los errores del horario de corte.
  // Los demás errores conservan el manejo centralizado.
  const esErrorDeCorte =
    status === 409 &&
    /horario de corte|período de gracia|plazo.*venc|fecha.*cerrad/i.test(detalle)

  if (error.config?.errorCorteLocal && esErrorDeCorte) {
    throw errorDelPortal
  }

  // El formulario ofrece abrir cada pedido existente: no duplicar el error en un aviso global.
  if (error.config?.conflictoPedidoLocal && status === 409 && codigo === 'PEDIDOS_EXISTENTES') {
    throw errorDelPortal
  }

  if (error.config?.sinAviso) throw errorDelPortal
  if (campo) throw errorDelPortal // lo muestra el formulario junto al campo

  const avisos = useAvisosStore()

  if (status === 0 || status >= 500) {
    if (await avisos.avisarConReintento(detalle)) return cliente.request(error.config)
    throw errorDelPortal
  }

  avisos.avisar(detalle, 'error')
  throw errorDelPortal
}

cliente.interceptors.request.use(agregarCsrf)
cliente.interceptors.response.use((respuesta) => respuesta, manejarError)

export default cliente