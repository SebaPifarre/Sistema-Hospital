/**
 * Botón "Iniciar sesión con Google" (Google Identity Services, GIS).
 *
 * GIS es la librería de Google que muestra el botón y la ventana para elegir la
 * cuenta. Cuando la persona elige una, devuelve un ID token (un JWT firmado por
 * Google). Ese token no es nuestra sesión: se manda una sola vez a
 * POST /api/auth/google, que lo verifica y crea la sesión igual que el login con
 * contraseña. No se guarda, no se loguea y no va en la URL.
 *
 * Por las tablets compartidas del comedor se usa solo el botón: sin One Tap (el
 * cartel automático "Continuar como...") ni selección automática de la cuenta.
 *
 * El Client ID sale de VITE_GOOGLE_CLIENT_ID. Si no está definido, el botón no se
 * muestra y el login con contraseña sigue funcionando igual.
 */
import { onMounted, onUnmounted, ref } from 'vue'

const CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID
const URL_SCRIPT = 'https://accounts.google.com/gsi/client'

let cargaDelScript = null // promesa compartida: el script se agrega una sola vez
let manejadorActual = null // lo que hay que hacer con el ID token (lo define la vista montada)
let inicializado = false

/**
 * Agrega el script de GIS a la página, una sola vez, y espera a que cargue.
 *
 * No va en index.html para no cargarlo en las pantallas que no lo usan.
 *
 * @returns {Promise<void>} se resuelve cuando window.google.accounts.id existe.
 */
function cargarScript() {
  if (window.google?.accounts?.id) return Promise.resolve()
  if (!cargaDelScript) {
    cargaDelScript = new Promise((resolver, rechazar) => {
      const script = document.createElement('script')
      script.src = URL_SCRIPT
      script.async = true
      script.onload = () => resolver()
      script.onerror = () => {
        cargaDelScript = null // que el próximo intento lo vuelva a pedir
        script.remove()
        rechazar(new Error('No se pudo cargar Google Identity Services'))
      }
      document.head.appendChild(script)
    })
  }
  return cargaDelScript
}

/**
 * Configura GIS una sola vez. El callback llama al manejador de la vista que esté
 * montada en ese momento, así volver al login no vuelve a inicializar la librería.
 */
function inicializar() {
  if (inicializado) return
  window.google.accounts.id.initialize({
    client_id: CLIENT_ID,
    callback: (respuesta) => manejadorActual?.(respuesta.credential),
    auto_select: false, // nunca entrar solo con la última cuenta usada
    cancel_on_tap_outside: true,
  })
  inicializado = true
}

/**
 * Dibuja el botón de Google dentro de un elemento de la vista.
 *
 * @example
 * const contenedorGoogle = ref(null)
 * const { disponible, error } = useBotonGoogle(contenedorGoogle, (idToken) => auth.loginConGoogle(idToken))
 * // en el template: <div v-if="disponible" ref="contenedorGoogle"></div>
 *
 * @param {import('vue').Ref<HTMLElement|null>} contenedor - elemento donde GIS dibuja el botón.
 * @param {(idToken: string) => void} alElegirCuenta - recibe el ID token de la cuenta elegida.
 * @returns {{ disponible: boolean, error: import('vue').Ref<string|null> }} disponible es false
 *   si no hay Client ID configurado; error tiene un mensaje si no se pudo cargar GIS.
 */
export function useBotonGoogle(contenedor, alElegirCuenta) {
  const disponible = Boolean(CLIENT_ID)
  const error = ref(null)

  onMounted(async () => {
    if (!disponible) return
    manejadorActual = alElegirCuenta
    try {
      await cargarScript()
    } catch {
      error.value = 'No se pudo cargar el inicio de sesión con Google. Revisá la conexión.'
      return
    }
    if (!contenedor.value) return // la vista se desmontó mientras cargaba el script
    inicializar()
    // la vista lo dibuja transparente encima de su propio botón: el tema no se ve, pero el ancho
    // tiene que cubrirlo entero para que cualquier punto del botón abra la ventana de Google
    window.google.accounts.id.renderButton(contenedor.value, {
      type: 'standard',
      theme: 'outline',
      size: 'large',
      text: 'signin_with',
      shape: 'rectangular',
      locale: 'es',
      width: Math.min(contenedor.value.offsetWidth || 320, 400), // GIS acepta hasta 400 px
    })
  })

  // fuera del login, una respuesta tardía de Google no tiene a quién llamar
  onUnmounted(() => {
    if (manejadorActual === alElegirCuenta) manejadorActual = null
  })

  return { disponible, error }
}

/**
 * Le indica a Google que no vuelva a elegir la cuenta sola en este navegador.
 *
 * Se llama al cerrar sesión. No cierra la sesión de Google del navegador: eso solo
 * lo puede hacer la persona desde su cuenta de Google.
 */
export function desactivarSeleccionAutomatica() {
  window.google?.accounts?.id?.disableAutoSelect()
}
