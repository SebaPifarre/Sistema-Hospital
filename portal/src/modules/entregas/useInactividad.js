/**
 * Cuenta regresiva de inactividad del kiosco.
 *
 * Mientras está activa, cada toque o tecla reinicia el tiempo. Si se agota, avisa para que
 * la pantalla vuelva a la búsqueda y la persona siguiente no vea los datos de la anterior.
 * "restante" va de 1 (recién reiniciada) a 0 y alimenta la barra de tiempo.
 */
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

const EVENTOS = ['pointerdown', 'keydown']
const PASO_MS = 250

/**
 * @param {object} opciones - configuración.
 * @param {number} opciones.segundos - tiempo sin actividad que se tolera.
 * @param {import('vue').Ref<boolean>} opciones.activa - la cuenta solo corre si es true.
 * @param {() => void} opciones.alVencer - se llama cuando se agota el tiempo.
 * @returns {{restante: import('vue').Ref<number>, reiniciar: () => void}} la fracción de tiempo que queda
 *   (1 a 0) y una función para reiniciar la cuenta.
 */
export function useInactividad({ segundos, activa, alVencer }) {
  const restante = ref(1)
  let ultimaActividad = Date.now()
  let temporizador = null

  function reiniciar() {
    ultimaActividad = Date.now()
    restante.value = 1
  }

  function paso() {
    const transcurrido = Date.now() - ultimaActividad
    restante.value = Math.max(0, 1 - transcurrido / (segundos * 1000))
    if (restante.value === 0) {
      reiniciar()
      alVencer()
    }
  }

  function arrancar() {
    detener()
    reiniciar()
    temporizador = setInterval(paso, PASO_MS)
  }

  function detener() {
    clearInterval(temporizador)
    temporizador = null
  }

  watch(
    activa,
    (valor) => {
      if (valor) arrancar()
      else {
        detener()
        restante.value = 1
      }
    },
    { immediate: true },
  )

  onMounted(() => EVENTOS.forEach((e) => window.addEventListener(e, reiniciar, true)))
  onBeforeUnmount(() => {
    detener()
    EVENTOS.forEach((e) => window.removeEventListener(e, reiniciar, true))
  })

  return { restante, reiniciar }
}
