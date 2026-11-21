/**
 * Detecta si el kiosco perdió la conexión con la API.
 *
 * Combina los eventos online/offline del navegador con un chequeo periódico a
 * GET /api/health (público). Responder cualquier cosa, incluso un 503 de mantenimiento,
 * es estar en línea: solo la falta de respuesta cuenta como "sin conexión". El resultado
 * queda en el store del kiosco, que lo lee el layout para mostrar la banda roja y la
 * pantalla para deshabilitar los botones.
 */
import { onBeforeUnmount, onMounted } from 'vue'
import cliente from '@/api/cliente'
import { useKioscoStore } from './useKiosco'

const CADA_MS = 15_000
const ESPERA_MAXIMA_MS = 5_000

export function useConexion() {
  const kiosco = useKioscoStore()
  let temporizador = null

  async function comprobar() {
    if (!navigator.onLine) {
      kiosco.enLinea = false
      return
    }
    try {
      await cliente.get('/health', { sinAviso: true, timeout: ESPERA_MAXIMA_MS })
      kiosco.enLinea = true
    } catch (error) {
      // con status 0 no hubo respuesta; cualquier otro código (503, 401...) es una respuesta
      kiosco.enLinea = error?.status !== 0
    }
  }

  const alCambiar = () => comprobar()

  onMounted(() => {
    window.addEventListener('online', alCambiar)
    window.addEventListener('offline', alCambiar)
    temporizador = setInterval(comprobar, CADA_MS)
    comprobar()
  })

  onBeforeUnmount(() => {
    window.removeEventListener('online', alCambiar)
    window.removeEventListener('offline', alCambiar)
    clearInterval(temporizador)
  })

  return { comprobar }
}
