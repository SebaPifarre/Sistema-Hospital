import { ref, computed, onMounted, onUnmounted } from 'vue'
import { cancelarPermisoPedido } from './services/pedidoService'
import { useAuthStore } from '@/stores/auth'

/**
 * Controla el aviso de diez minutos y cancela el permiso al abandonar el formulario.
 * El reloj del navegador es solo informativo; Flask decide si se puede guardar.
 * El token nunca se persiste en localStorage ni sessionStorage.
 */
export function usePermisoPedido(permiso, fechaInicio = null) {
  const instante = ref(Date.now())
  let intervalo

  /**
 * Obtiene el horario de corte correspondiente a la operación.
 *
 * Para modificar y eliminar, Flask ya devuelve el corte correcto.
 * Para crear, lo calculamos según la fecha seleccionada.
 */
const corte = computed(() => {
  if (!permiso?.fecha_corte) return null

  // El pedido ya existe: utilizamos el corte calculado por Flask.
  if (permiso.operacion !== 'crear') {
    return new Date(permiso.fecha_corte).getTime()
  }

  // Para crear necesitamos conocer la fecha seleccionada.
  if (!fechaInicio?.value) return null

  const dia = new Date(`${fechaInicio.value}T12:00:00Z`)

  dia.setUTCDate(dia.getUTCDate() - 1)

  const diaAnterior = dia.toISOString().slice(0, 10)
  const hora = permiso.fecha_corte.slice(11, 19)

  return new Date(`${diaAnterior}T${hora}-03:00`).getTime()
})

  const vencimiento = computed(() =>
    corte.value == null ? null : corte.value + 10 * 60_000
  )

  /**
  * Comprueba que el formulario se haya abierto antes o
  * exactamente en el horario de corte del pedido.
  */
const aperturaValida = computed(() => {
  if (!permiso?.fecha_apertura || corte.value == null) {
    return false
  }

  const apertura = new Date(permiso.fecha_apertura).getTime()

  return apertura <= corte.value
})

/**
 * Indica que la fecha seleccionada ya tenía el corte
 * vencido cuando se abrió el formulario.
 */
const fechaNoHabilitada = computed(() =>
  corte.value != null && !aperturaValida.value
)


  const enGracia = computed(() =>
    aperturaValida.value &&
    instante.value > corte.value &&
    instante.value <= vencimiento.value
    )

  const vencido = computed(() =>
  aperturaValida.value &&
  instante.value > vencimiento.value
)

  const restante = computed(() => {
    if (!enGracia.value) return ''

    const total = Math.max(
      0,
      Math.ceil((vencimiento.value - instante.value) / 1000)
    )

    return `${String(Math.floor(total / 60)).padStart(2, '0')}:${String(total % 60).padStart(2, '0')}`
  })

  let consumido = false

  /**
   * Impide cancelar una autorización que ya se consumió al guardar.
   */
  function marcarConsumido() {
    consumido = true
  }

  /**
   * Solicita cancelación sin bloquear el cierre del modal.
   */
  function cancelar() {
    if (!consumido && permiso?.token) {
      const token = permiso.token

      consumido = true

      cancelarPermisoPedido(token).catch(() => {})
    }
  }

  /**
   * Intenta invalidar el permiso aun cuando la pestaña
   * se recarga o se cierra.
   */
  function cancelarAlSalir() {
    if (consumido || !permiso?.token) return

    consumido = true

    const csrf = useAuthStore().csrfToken
    const base = (import.meta.env.VITE_API_URL || '/api').replace(/\/$/, '')

    fetch(`${base}/requests/operation-permits/${permiso.token}`, {
      method: 'DELETE',
      credentials: 'include',
      keepalive: true,
      headers: csrf ? { 'X-CSRF-TOKEN': csrf } : {},
    }).catch(() => {})
  }

  onMounted(() => {
    intervalo = window.setInterval(() => {
      instante.value = Date.now()
    }, 1000)

    window.addEventListener('pagehide', cancelarAlSalir)
  })

  onUnmounted(() => {
    clearInterval(intervalo)

    window.removeEventListener('pagehide', cancelarAlSalir)

    cancelar()
  })

  return {
    enGracia,
    vencido,
    fechaNoHabilitada,
    restante,
    cancelar,
    marcarConsumido
    }
}